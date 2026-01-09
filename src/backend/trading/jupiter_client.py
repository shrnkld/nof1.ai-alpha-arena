"""
Jupiter v6 API client for Solana DEX aggregation.

Jupiter provides the best swap prices by routing through multiple DEXs
and liquidity sources on Solana.
"""

import logging
from typing import Optional, Dict, Any
import httpx
from src.backend.trading.types import SwapQuote, OrderResult
from src.backend.config_loader import CONFIG


class JupiterClient:
    """
    Jupiter v6 API client for best-price swap routing.
    
    Jupiter aggregates liquidity from multiple Solana DEXs to provide
    the best possible swap prices with minimal slippage.
    """
    
    def __init__(self):
        """Initialize Jupiter client with API endpoint."""
        self.base_url = "https://quote-api.jup.ag/v6"
        self.http_client = httpx.AsyncClient(timeout=30.0)
        self.logger = logging.getLogger(__name__)
    
    async def get_quote(
        self,
        input_mint: str,
        output_mint: str,
        amount: int,
        slippage_bps: int = 50
    ) -> Optional[SwapQuote]:
        """
        Get swap quote from Jupiter aggregator.
        
        Args:
            input_mint: Input token mint address (e.g., USDC)
            output_mint: Output token mint address (e.g., SOL)
            amount: Input amount in smallest units (lamports for SOL, base units for tokens)
            slippage_bps: Slippage tolerance in basis points (50 = 0.5%)
            
        Returns:
            SwapQuote object with routing information, or None if quote fails
            
        Raises:
            Exception: If API request fails
        """
        try:
            params = {
                "inputMint": input_mint,
                "outputMint": output_mint,
                "amount": str(amount),
                "slippageBps": str(slippage_bps),
                "onlyDirectRoutes": "false",  # Allow multi-hop routes for better prices
                "asLegacyTransaction": "false"  # Use versioned transactions
            }
            
            self.logger.info(f"Fetching Jupiter quote: {amount} {input_mint[:8]}... → {output_mint[:8]}...")
            
            response = await self.http_client.get(
                f"{self.base_url}/quote",
                params=params
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Extract quote data
            quote = SwapQuote(
                input_mint=data["inputMint"],
                output_mint=data["outputMint"],
                input_amount=int(data["inAmount"]),
                output_amount=int(data["outAmount"]),
                price_impact=float(data.get("priceImpactPct", 0)),
                slippage_bps=slippage_bps,
                route_plan=data.get("routePlan", []),
                other_amount_threshold=int(data.get("otherAmountThreshold", 0)),
                swap_mode=data.get("swapMode", "ExactIn"),
                fees=data.get("fees", {})
            )
            
            self.logger.info(
                f"Quote received: {quote.output_amount} output "
                f"(price impact: {quote.price_impact:.4f}%)"
            )
            
            return quote
            
        except httpx.HTTPStatusError as e:
            self.logger.error(f"Jupiter API error: {e.response.status_code} - {e.response.text}")
            return None
        except Exception as e:
            self.logger.error(f"Failed to get Jupiter quote: {e}")
            return None
    
    async def get_swap_transaction(
        self,
        quote_response: Dict[str, Any],
        user_public_key: str,
        wrap_unwrap_sol: bool = True,
        priority_fee_lamports: Optional[int] = None
    ) -> Optional[str]:
        """
        Get serialized swap transaction from quote.
        
        Args:
            quote_response: Raw quote response from get_quote()
            user_public_key: User's Solana public key (base58 string)
            wrap_unwrap_sol: Automatically wrap/unwrap SOL
            priority_fee_lamports: Priority fee for faster confirmation
            
        Returns:
            Base64-encoded serialized transaction, or None if fails
            
        Raises:
            Exception: If API request fails
        """
        try:
            # Use configured priority fee if not specified
            if priority_fee_lamports is None:
                priority_fee_lamports = CONFIG.get("solana_priority_fee_lamports", 10000)
            
            payload = {
                "quoteResponse": quote_response,
                "userPublicKey": user_public_key,
                "wrapAndUnwrapSol": wrap_unwrap_sol,
                "dynamicComputeUnitLimit": True,  # Auto-calculate compute units
                "prioritizationFeeLamports": priority_fee_lamports
            }
            
            self.logger.info("Building swap transaction...")
            
            response = await self.http_client.post(
                f"{self.base_url}/swap",
                json=payload
            )
            response.raise_for_status()
            
            data = response.json()
            swap_transaction = data.get("swapTransaction")
            
            if not swap_transaction:
                self.logger.error("No swap transaction in response")
                return None
            
            self.logger.info("Swap transaction built successfully")
            return swap_transaction
            
        except httpx.HTTPStatusError as e:
            self.logger.error(f"Jupiter swap API error: {e.response.status_code} - {e.response.text}")
            return None
        except Exception as e:
            self.logger.error(f"Failed to get swap transaction: {e}")
            return None
    
    async def execute_swap(
        self,
        input_mint: str,
        output_mint: str,
        amount: int,
        slippage_bps: int,
        user_public_key: str,
        sign_and_send_fn
    ) -> OrderResult:
        """
        Complete swap flow: quote → transaction → sign → send.
        
        This is a convenience method that combines all steps.
        
        Args:
            input_mint: Input token mint address
            output_mint: Output token mint address
            amount: Input amount in smallest units
            slippage_bps: Slippage tolerance in basis points
            user_public_key: User's Solana public key
            sign_and_send_fn: Async function to sign and send transaction
            
        Returns:
            OrderResult with execution details
        """
        try:
            # Step 1: Get quote
            quote = await self.get_quote(input_mint, output_mint, amount, slippage_bps)
            if not quote:
                return OrderResult(
                    success=False,
                    error="Failed to get quote from Jupiter"
                )
            
            # Convert quote to dict for API
            quote_dict = quote.to_dict()
            
            # Step 2: Get swap transaction
            swap_tx = await self.get_swap_transaction(
                quote_response=quote_dict,
                user_public_key=user_public_key
            )
            
            if not swap_tx:
                return OrderResult(
                    success=False,
                    error="Failed to build swap transaction"
                )
            
            # Step 3: Sign and send transaction
            result = await sign_and_send_fn(swap_tx)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Swap execution failed: {e}")
            return OrderResult(
                success=False,
                error=str(e)
            )
    
    async def get_token_price(
        self,
        token_mint: str,
        vs_token: str = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"  # USDC
    ) -> Optional[float]:
        """
        Get token price in terms of another token (default: USDC).
        
        Args:
            token_mint: Token mint address to get price for
            vs_token: Quote token mint address (default: USDC)
            
        Returns:
            Price as float, or None if fails
        """
        try:
            # Get quote for 1 token unit
            quote = await self.get_quote(
                input_mint=token_mint,
                output_mint=vs_token,
                amount=1_000_000_000,  # 1 token (assuming 9 decimals)
                slippage_bps=50
            )
            
            if not quote:
                return None
            
            # Calculate price
            price = quote.output_amount / quote.input_amount
            return price
            
        except Exception as e:
            self.logger.error(f"Failed to get token price: {e}")
            return None
    
    async def close(self):
        """Close HTTP client."""
        await self.http_client.aclose()
    
    def __del__(self):
        """Cleanup on deletion."""
        try:
            import asyncio
            loop = asyncio.get_event_loop()
            if loop.is_running():
                loop.create_task(self.close())
            else:
                loop.run_until_complete(self.close())
        except Exception:
            pass
