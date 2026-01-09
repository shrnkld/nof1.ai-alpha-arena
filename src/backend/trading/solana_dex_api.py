"""
Solana DEX trading implementation using Jupiter aggregator.

This module provides a complete trading backend for Solana DEXs,
implementing the BaseTradingAPI interface.
"""

import asyncio
import logging
import base64
from typing import Dict, List, Optional
from solana.rpc.async_api import AsyncClient
from solana.rpc.commitment import Confirmed
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.transaction import VersionedTransaction
from solders.signature import Signature
from spl.token.async_client import AsyncToken
from spl.token.constants import TOKEN_PROGRAM_ID

from src.backend.config_loader import CONFIG
from src.backend.trading.base_trading_api import BaseTradingAPI
from src.backend.trading.types import OrderResult
from src.backend.trading.jupiter_client import JupiterClient
from src.backend.trading.solana_token_registry import get_token_registry


class SolanaDexAPI(BaseTradingAPI):
    """
    Solana DEX implementation using Jupiter aggregator.
    
    This class provides a complete trading backend for Solana DEXs,
    routing swaps through Jupiter for best prices.
    """
    
    def __init__(self):
        """Initialize Solana DEX API with wallet and RPC connection."""
        self.logger = logging.getLogger(__name__)
        
        # Load configuration
        rpc_url = CONFIG.get("solana_rpc_url", "https://api.mainnet-beta.solana.com")
        private_key = CONFIG.get("solana_private_key")
        
        if not private_key or private_key == "your_base58_private_key_here":
            raise ValueError(
                "SOLANA_PRIVATE_KEY must be set in .env file. "
                "Generate a keypair with: solana-keygen new"
            )
        
        # Initialize RPC client
        self.client = AsyncClient(rpc_url, commitment=Confirmed)
        self.logger.info(f"Connected to Solana RPC: {rpc_url}")
        
        # Load wallet keypair
        try:
            # Try to decode as base58 private key
            import base58
            secret_key = base58.b58decode(private_key)
            self.keypair = Keypair.from_bytes(secret_key)
            self.logger.info(f"Loaded wallet: {self.keypair.pubkey()}")
        except Exception as e:
            raise ValueError(f"Invalid SOLANA_PRIVATE_KEY format: {e}")
        
        # Initialize Jupiter client
        self.jupiter = JupiterClient()
        
        # Initialize token registry
        self.token_registry = get_token_registry()
        
        # Configuration
        self.slippage_bps = CONFIG.get("solana_slippage_bps", 50)
        self.priority_fee = CONFIG.get("solana_priority_fee_lamports", 10000)
        self.compute_unit_limit = CONFIG.get("solana_compute_unit_limit", 200000)
        
        # USDC mint (used as quote currency)
        self.usdc_mint = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
    
    async def place_buy_order(
        self,
        asset: str,
        amount: float,
        slippage: float = 0.01,
        **kwargs
    ) -> OrderResult:
        """
        Place a buy order (USDC → asset).
        
        Args:
            asset: Asset symbol to buy (e.g., "SOL", "BONK")
            amount: Amount to buy in asset units
            slippage: Slippage tolerance (0.01 = 1%)
            **kwargs: Additional parameters
            
        Returns:
            OrderResult with execution details
        """
        try:
            self.logger.info(f"Placing buy order: {amount} {asset}")
            
            # Get mint addresses
            output_mint = self.token_registry.get_mint_address(asset)
            if not output_mint:
                return OrderResult(
                    success=False,
                    error=f"Unknown token: {asset}"
                )
            
            # Get current price to calculate USDC amount needed
            current_price = await self.get_current_price(asset)
            if not current_price:
                return OrderResult(
                    success=False,
                    error=f"Failed to get price for {asset}"
                )
            
            # Calculate USDC amount needed (with buffer for slippage)
            usdc_amount = amount * current_price * (1 + slippage)
            usdc_lamports = self.token_registry.amount_to_lamports("USDC", usdc_amount)
            
            # Execute swap: USDC → asset
            slippage_bps = int(slippage * 10000)
            result = await self._execute_jupiter_swap(
                input_mint=self.usdc_mint,
                output_mint=output_mint,
                amount=usdc_lamports,
                slippage_bps=slippage_bps
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Buy order failed: {e}")
            return OrderResult(
                success=False,
                error=str(e)
            )
    
    async def place_sell_order(
        self,
        asset: str,
        amount: float,
        slippage: float = 0.01,
        **kwargs
    ) -> OrderResult:
        """
        Place a sell order (asset → USDC).
        
        Args:
            asset: Asset symbol to sell (e.g., "SOL", "BONK")
            amount: Amount to sell in asset units
            slippage: Slippage tolerance (0.01 = 1%)
            **kwargs: Additional parameters
            
        Returns:
            OrderResult with execution details
        """
        try:
            self.logger.info(f"Placing sell order: {amount} {asset}")
            
            # Get mint address
            input_mint = self.token_registry.get_mint_address(asset)
            if not input_mint:
                return OrderResult(
                    success=False,
                    error=f"Unknown token: {asset}"
                )
            
            # Convert amount to lamports
            amount_lamports = self.token_registry.amount_to_lamports(asset, amount)
            
            # Execute swap: asset → USDC
            slippage_bps = int(slippage * 10000)
            result = await self._execute_jupiter_swap(
                input_mint=input_mint,
                output_mint=self.usdc_mint,
                amount=amount_lamports,
                slippage_bps=slippage_bps
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Sell order failed: {e}")
            return OrderResult(
                success=False,
                error=str(e)
            )
    
    async def place_take_profit(
        self,
        asset: str,
        is_buy: bool,
        amount: float,
        tp_price: float
    ) -> OrderResult:
        """
        Place a take-profit order (simulated via polling).
        
        Note: Solana DEXs don't have native TP orders. This would require
        a separate monitoring service or third-party protocol.
        
        Args:
            asset: Asset symbol
            is_buy: True if original position is long
            amount: Amount to close
            tp_price: Trigger price
            
        Returns:
            OrderResult indicating TP orders are not supported
        """
        self.logger.warning("Take-profit orders not natively supported on Solana DEXs")
        return OrderResult(
            success=False,
            error="Take-profit orders require external monitoring service (not yet implemented)"
        )
    
    async def place_stop_loss(
        self,
        asset: str,
        is_buy: bool,
        amount: float,
        sl_price: float
    ) -> OrderResult:
        """
        Place a stop-loss order (simulated via polling).
        
        Note: Solana DEXs don't have native SL orders. This would require
        a separate monitoring service or third-party protocol.
        
        Args:
            asset: Asset symbol
            is_buy: True if original position is long
            amount: Amount to close
            sl_price: Trigger price
            
        Returns:
            OrderResult indicating SL orders are not supported
        """
        self.logger.warning("Stop-loss orders not natively supported on Solana DEXs")
        return OrderResult(
            success=False,
            error="Stop-loss orders require external monitoring service (not yet implemented)"
        )
    
    async def get_user_state(self) -> Dict:
        """
        Get user account state with balance and positions.
        
        Returns:
            Dictionary with balance, total_value, and positions
        """
        try:
            # Get SOL balance
            sol_balance = await self._get_sol_balance()
            
            # Get USDC balance (main quote currency)
            usdc_balance = await self._get_token_balance(self.usdc_mint)
            
            # For DEX trading, we don't have "positions" like perpetuals
            # Instead, we track token balances
            positions = []
            
            # Calculate total value in USDC
            sol_price = await self.get_current_price("SOL")
            total_value = usdc_balance + (sol_balance * sol_price if sol_price else 0)
            
            return {
                "balance": usdc_balance,  # Available USDC
                "total_value": total_value,  # Total value in USDC
                "positions": positions  # No positions for spot trading
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get user state: {e}")
            return {
                "balance": 0.0,
                "total_value": 0.0,
                "positions": []
            }
    
    async def get_current_price(self, asset: str) -> float:
        """
        Get current market price for asset (in USDC).
        
        Args:
            asset: Asset symbol (e.g., "SOL", "BONK")
            
        Returns:
            Current price in USDC
        """
        try:
            mint = self.token_registry.get_mint_address(asset)
            if not mint:
                self.logger.error(f"Unknown token: {asset}")
                return 0.0
            
            # Get price from Jupiter
            price = await self.jupiter.get_token_price(mint, self.usdc_mint)
            return price if price else 0.0
            
        except Exception as e:
            self.logger.error(f"Failed to get price for {asset}: {e}")
            return 0.0
    
    async def get_open_orders(self) -> List[Dict]:
        """
        Get list of open orders.
        
        Note: DEXs don't have traditional "open orders". This returns empty list.
        
        Returns:
            Empty list (DEXs execute immediately)
        """
        return []
    
    async def cancel_order(self, asset: str, order_id: str) -> bool:
        """
        Cancel a specific order.
        
        Note: DEX swaps execute immediately, so there's nothing to cancel.
        
        Args:
            asset: Asset symbol
            order_id: Order identifier
            
        Returns:
            False (not applicable for DEXs)
        """
        self.logger.warning("DEX swaps execute immediately - no orders to cancel")
        return False
    
    async def cancel_all_orders(self, asset: str) -> Dict:
        """
        Cancel all orders for an asset.
        
        Note: DEX swaps execute immediately, so there's nothing to cancel.
        
        Args:
            asset: Asset symbol
            
        Returns:
            Status dictionary
        """
        return {
            "status": "ok",
            "cancelled_count": 0,
            "message": "DEX swaps execute immediately - no orders to cancel"
        }
    
    async def get_recent_fills(self, limit: int = 50) -> List[Dict]:
        """
        Get recent filled orders.
        
        Note: Would require parsing transaction history. Not implemented yet.
        
        Args:
            limit: Maximum number of fills to return
            
        Returns:
            Empty list (not yet implemented)
        """
        self.logger.warning("Transaction history parsing not yet implemented")
        return []
    
    def round_size(self, asset: str, amount: float) -> float:
        """
        Round order size to asset precision.
        
        Args:
            asset: Asset symbol
            amount: Amount to round
            
        Returns:
            Rounded amount
        """
        decimals = self.token_registry.get_decimals(asset)
        return round(amount, decimals)
    
    # Helper methods
    
    async def _execute_jupiter_swap(
        self,
        input_mint: str,
        output_mint: str,
        amount: int,
        slippage_bps: int
    ) -> OrderResult:
        """
        Execute swap via Jupiter aggregator.
        
        Args:
            input_mint: Input token mint address
            output_mint: Output token mint address
            amount: Input amount in lamports
            slippage_bps: Slippage tolerance in basis points
            
        Returns:
            OrderResult with execution details
        """
        try:
            # Get quote
            quote = await self.jupiter.get_quote(
                input_mint=input_mint,
                output_mint=output_mint,
                amount=amount,
                slippage_bps=slippage_bps
            )
            
            if not quote:
                return OrderResult(
                    success=False,
                    error="Failed to get quote from Jupiter"
                )
            
            # Get swap transaction
            swap_tx_base64 = await self.jupiter.get_swap_transaction(
                quote_response=quote.to_dict(),
                user_public_key=str(self.keypair.pubkey())
            )
            
            if not swap_tx_base64:
                return OrderResult(
                    success=False,
                    error="Failed to build swap transaction"
                )
            
            # Deserialize transaction
            swap_tx_bytes = base64.b64decode(swap_tx_base64)
            transaction = VersionedTransaction.from_bytes(swap_tx_bytes)
            
            # Simulate transaction
            is_valid = await self._simulate_transaction(transaction)
            if not is_valid:
                return OrderResult(
                    success=False,
                    error="Transaction simulation failed"
                )
            
            # Sign transaction
            transaction.sign([self.keypair])
            
            # Send transaction with retry
            signature = await self._send_with_retry(transaction)
            
            if not signature:
                return OrderResult(
                    success=False,
                    error="Failed to send transaction"
                )
            
            self.logger.info(f"Swap successful: {signature}")
            
            return OrderResult(
                success=True,
                tx_hash=str(signature),
                filled_amount=quote.output_amount / (10 ** self.token_registry.get_decimals("USDC"))
            )
            
        except Exception as e:
            self.logger.error(f"Swap execution failed: {e}")
            return OrderResult(
                success=False,
                error=str(e)
            )
    
    async def _simulate_transaction(self, transaction: VersionedTransaction) -> bool:
        """
        Simulate transaction before sending.
        
        Args:
            transaction: Transaction to simulate
            
        Returns:
            True if simulation succeeds, False otherwise
        """
        try:
            self.logger.info("Simulating transaction...")
            
            # Simulate transaction
            result = await self.client.simulate_transaction(transaction)
            
            if result.value.err:
                self.logger.error(f"Simulation failed: {result.value.err}")
                return False
            
            self.logger.info("Simulation successful")
            return True
            
        except Exception as e:
            self.logger.error(f"Simulation error: {e}")
            return False
    
    async def _send_with_retry(
        self,
        transaction: VersionedTransaction,
        max_retries: int = 3
    ) -> Optional[Signature]:
        """
        Send transaction with retry logic.
        
        Args:
            transaction: Signed transaction to send
            max_retries: Maximum number of retry attempts
            
        Returns:
            Transaction signature if successful, None otherwise
        """
        for attempt in range(max_retries):
            try:
                self.logger.info(f"Sending transaction (attempt {attempt + 1}/{max_retries})...")
                
                # Send transaction
                result = await self.client.send_transaction(transaction)
                signature = result.value
                
                self.logger.info(f"Transaction sent: {signature}")
                
                # Wait for confirmation
                await self._wait_for_confirmation(signature)
                
                return signature
                
            except Exception as e:
                self.logger.error(f"Send attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                continue
        
        return None
    
    async def _wait_for_confirmation(
        self,
        signature: Signature,
        timeout: int = 60
    ):
        """
        Wait for transaction confirmation.
        
        Args:
            signature: Transaction signature to wait for
            timeout: Maximum wait time in seconds
        """
        try:
            self.logger.info(f"Waiting for confirmation: {signature}")
            
            # Poll for confirmation
            start_time = asyncio.get_event_loop().time()
            while True:
                if asyncio.get_event_loop().time() - start_time > timeout:
                    raise TimeoutError("Transaction confirmation timeout")
                
                status = await self.client.get_signature_statuses([signature])
                if status.value and status.value[0]:
                    if status.value[0].confirmation_status:
                        self.logger.info("Transaction confirmed")
                        return
                
                await asyncio.sleep(2)
                
        except Exception as e:
            self.logger.error(f"Confirmation wait failed: {e}")
            raise
    
    async def _get_sol_balance(self) -> float:
        """
        Get SOL balance for wallet.
        
        Returns:
            SOL balance as float
        """
        try:
            response = await self.client.get_balance(self.keypair.pubkey())
            lamports = response.value
            return lamports / 1e9  # Convert lamports to SOL
        except Exception as e:
            self.logger.error(f"Failed to get SOL balance: {e}")
            return 0.0
    
    async def _get_token_balance(self, mint_address: str) -> float:
        """
        Get SPL token balance for wallet.
        
        Args:
            mint_address: Token mint address
            
        Returns:
            Token balance as float
        """
        try:
            mint_pubkey = Pubkey.from_string(mint_address)
            
            # Get token accounts for this mint
            response = await self.client.get_token_accounts_by_owner(
                self.keypair.pubkey(),
                {"mint": mint_pubkey}
            )
            
            if not response.value:
                return 0.0
            
            # Sum balances from all accounts
            total_balance = 0
            for account in response.value:
                token_amount = account.account.data.parsed["info"]["tokenAmount"]
                total_balance += float(token_amount["uiAmount"])
            
            return total_balance
            
        except Exception as e:
            self.logger.error(f"Failed to get token balance: {e}")
            return 0.0
    
    async def close(self):
        """Close connections."""
        await self.client.close()
        await self.jupiter.close()
