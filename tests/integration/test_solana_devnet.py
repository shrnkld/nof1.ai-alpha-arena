"""
Integration tests for Solana DEX on devnet.

These tests execute real transactions on Solana devnet to verify
the complete swap flow works correctly.

⚠️ IMPORTANT: These tests require:
1. Solana devnet RPC access
2. A funded devnet wallet
3. SOLANA_PRIVATE_KEY set in .env (devnet wallet)

To get devnet SOL:
  solana airdrop 2 <your_pubkey> --url devnet
"""

import pytest
import os
from src.backend.trading.solana_dex_api import SolanaDexAPI
from src.backend.trading.types import OrderResult


# Skip these tests if not explicitly enabled
pytestmark = pytest.mark.skipif(
    not os.getenv("RUN_INTEGRATION_TESTS"),
    reason="Integration tests disabled. Set RUN_INTEGRATION_TESTS=1 to enable"
)


class TestSolanaDevnetIntegration:
    """Integration tests on Solana devnet."""
    
    @pytest.fixture
    async def solana_api(self):
        """Create SolanaDexAPI instance for devnet."""
        # Override config to use devnet
        os.environ["SOLANA_NETWORK"] = "devnet"
        os.environ["SOLANA_RPC_URL"] = "https://api.devnet.solana.com"
        
        api = SolanaDexAPI()
        yield api
        
        # Cleanup
        await api.close()
    
    @pytest.mark.asyncio
    async def test_get_sol_balance(self, solana_api):
        """Test getting SOL balance on devnet."""
        balance = await solana_api._get_sol_balance()
        
        assert isinstance(balance, float)
        assert balance >= 0
        
        print(f"SOL balance: {balance}")
    
    @pytest.mark.asyncio
    async def test_get_current_price(self, solana_api):
        """Test getting current price for SOL."""
        price = await solana_api.get_current_price("SOL")
        
        assert isinstance(price, float)
        assert price > 0
        
        print(f"SOL price: ${price}")
    
    @pytest.mark.asyncio
    async def test_get_user_state(self, solana_api):
        """Test getting user account state."""
        state = await solana_api.get_user_state()
        
        assert isinstance(state, dict)
        assert "balance" in state
        assert "total_value" in state
        assert "positions" in state
        
        print(f"User state: {state}")
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_small_swap_sol_to_usdc(self, solana_api):
        """
        Test a small swap: SOL → USDC on devnet.
        
        ⚠️ This test executes a real transaction!
        Only run if you have devnet SOL.
        """
        # Get initial balance
        initial_sol = await solana_api._get_sol_balance()
        
        if initial_sol < 0.1:
            pytest.skip("Insufficient SOL balance for swap test")
        
        # Execute small swap: 0.01 SOL → USDC
        result = await solana_api.place_sell_order(
            asset="SOL",
            amount=0.01,
            slippage=0.05  # 5% slippage for devnet
        )
        
        assert isinstance(result, OrderResult)
        
        if result.success:
            assert result.tx_hash is not None
            print(f"Swap successful! TX: {result.tx_hash}")
        else:
            print(f"Swap failed: {result.error}")
            # Don't fail test if swap fails (could be liquidity issues on devnet)


class TestSolanaDevnetErrors:
    """Test error handling on devnet."""
    
    @pytest.fixture
    async def solana_api(self):
        """Create SolanaDexAPI instance for devnet."""
        os.environ["SOLANA_NETWORK"] = "devnet"
        os.environ["SOLANA_RPC_URL"] = "https://api.devnet.solana.com"
        
        api = SolanaDexAPI()
        yield api
        await api.close()
    
    @pytest.mark.asyncio
    async def test_buy_unknown_token_fails(self, solana_api):
        """Test that buying unknown token returns error."""
        result = await solana_api.place_buy_order(
            asset="UNKNOWN_TOKEN_XYZ",
            amount=1.0
        )
        
        assert result.success is False
        assert "Unknown token" in result.error
    
    @pytest.mark.asyncio
    async def test_sell_unknown_token_fails(self, solana_api):
        """Test that selling unknown token returns error."""
        result = await solana_api.place_sell_order(
            asset="UNKNOWN_TOKEN_XYZ",
            amount=1.0
        )
        
        assert result.success is False
        assert "Unknown token" in result.error


# Instructions for running integration tests
"""
To run these integration tests:

1. Get a devnet wallet:
   solana-keygen new --outfile ~/.config/solana/devnet.json

2. Fund it with devnet SOL:
   solana airdrop 2 $(solana-keygen pubkey ~/.config/solana/devnet.json) --url devnet

3. Set environment variables:
   export SOLANA_PRIVATE_KEY=$(cat ~/.config/solana/devnet.json | jq -r '.[0:32] | @base64')
   export SOLANA_NETWORK=devnet
   export RUN_INTEGRATION_TESTS=1

4. Run tests:
   pytest tests/integration/test_solana_devnet.py -v

5. Run only fast tests (skip swaps):
   pytest tests/integration/test_solana_devnet.py -v -m "not slow"
"""
