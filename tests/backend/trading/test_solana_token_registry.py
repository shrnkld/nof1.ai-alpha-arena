"""
Unit tests for SolanaTokenRegistry.

Tests token symbol mapping, decimal conversion, and registry operations.
"""

import pytest
from src.backend.trading.solana_token_registry import (
    SolanaTokenRegistry,
    get_token_registry,
    SOLANA_TOKENS
)


class TestSolanaTokenRegistry:
    """Test suite for SolanaTokenRegistry."""
    
    def test_registry_initialization(self):
        """Test that registry initializes with default tokens."""
        registry = SolanaTokenRegistry()
        assert len(registry.tokens) > 0
        assert "SOL" in registry.tokens
        assert "USDC" in registry.tokens
    
    def test_get_mint_address_for_known_token(self):
        """Test getting mint address for known tokens."""
        registry = SolanaTokenRegistry()
        
        sol_mint = registry.get_mint_address("SOL")
        assert sol_mint == "So11111111111111111111111111111111111111112"
        
        usdc_mint = registry.get_mint_address("USDC")
        assert usdc_mint == "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
    
    def test_get_mint_address_case_insensitive(self):
        """Test that symbol lookup is case-insensitive."""
        registry = SolanaTokenRegistry()
        
        assert registry.get_mint_address("sol") == registry.get_mint_address("SOL")
        assert registry.get_mint_address("usdc") == registry.get_mint_address("USDC")
        assert registry.get_mint_address("Bonk") == registry.get_mint_address("BONK")
    
    def test_get_mint_address_for_unknown_token(self):
        """Test that unknown tokens return None."""
        registry = SolanaTokenRegistry()
        assert registry.get_mint_address("UNKNOWN_TOKEN") is None
    
    def test_get_mint_address_treats_long_string_as_mint(self):
        """Test that long strings are treated as mint addresses."""
        registry = SolanaTokenRegistry()
        
        # 44-character base58 string (typical mint address length)
        fake_mint = "11111111111111111111111111111111111111111111"
        result = registry.get_mint_address(fake_mint)
        assert result == fake_mint
    
    def test_get_decimals_for_known_tokens(self):
        """Test getting decimals for known tokens."""
        registry = SolanaTokenRegistry()
        
        assert registry.get_decimals("SOL") == 9
        assert registry.get_decimals("USDC") == 6
        assert registry.get_decimals("BONK") == 5
    
    def test_get_decimals_defaults_to_9(self):
        """Test that unknown tokens default to 9 decimals."""
        registry = SolanaTokenRegistry()
        assert registry.get_decimals("UNKNOWN") == 9
    
    def test_get_token_info(self):
        """Test getting full token information."""
        registry = SolanaTokenRegistry()
        
        sol_info = registry.get_token_info("SOL")
        assert sol_info is not None
        assert sol_info["symbol"] == "SOL"
        assert sol_info["decimals"] == 9
        assert sol_info["name"] == "Solana"
        assert "mint" in sol_info
    
    def test_add_custom_token(self):
        """Test adding a custom token to registry."""
        registry = SolanaTokenRegistry()
        
        registry.add_token(
            symbol="CUSTOM",
            mint="CustomMintAddress123456789",
            decimals=8,
            name="Custom Token"
        )
        
        assert "CUSTOM" in registry.tokens
        assert registry.get_mint_address("CUSTOM") == "CustomMintAddress123456789"
        assert registry.get_decimals("CUSTOM") == 8
    
    def test_get_all_symbols(self):
        """Test getting all registered symbols."""
        registry = SolanaTokenRegistry()
        symbols = registry.get_all_symbols()
        
        assert isinstance(symbols, list)
        assert "SOL" in symbols
        assert "USDC" in symbols
        assert len(symbols) >= 10  # At least 10 default tokens
    
    def test_amount_to_lamports(self):
        """Test converting human-readable amount to lamports."""
        registry = SolanaTokenRegistry()
        
        # SOL: 9 decimals
        assert registry.amount_to_lamports("SOL", 1.0) == 1_000_000_000
        assert registry.amount_to_lamports("SOL", 0.5) == 500_000_000
        
        # USDC: 6 decimals
        assert registry.amount_to_lamports("USDC", 1.0) == 1_000_000
        assert registry.amount_to_lamports("USDC", 100.0) == 100_000_000
    
    def test_lamports_to_amount(self):
        """Test converting lamports to human-readable amount."""
        registry = SolanaTokenRegistry()
        
        # SOL: 9 decimals
        assert registry.lamports_to_amount("SOL", 1_000_000_000) == 1.0
        assert registry.lamports_to_amount("SOL", 500_000_000) == 0.5
        
        # USDC: 6 decimals
        assert registry.lamports_to_amount("USDC", 1_000_000) == 1.0
        assert registry.lamports_to_amount("USDC", 100_000_000) == 100.0
    
    def test_round_trip_conversion(self):
        """Test that amount → lamports → amount is lossless."""
        registry = SolanaTokenRegistry()
        
        original_amount = 123.456789
        lamports = registry.amount_to_lamports("SOL", original_amount)
        converted_back = registry.lamports_to_amount("SOL", lamports)
        
        # Should be equal within floating point precision
        assert abs(converted_back - original_amount) < 1e-9


class TestTokenRegistrySingleton:
    """Test singleton pattern for token registry."""
    
    def test_get_token_registry_returns_singleton(self):
        """Test that get_token_registry returns the same instance."""
        registry1 = get_token_registry()
        registry2 = get_token_registry()
        
        assert registry1 is registry2
    
    def test_singleton_persists_custom_tokens(self):
        """Test that custom tokens persist across singleton calls."""
        registry1 = get_token_registry()
        registry1.add_token("TEST", "TestMint123", 8, "Test Token")
        
        registry2 = get_token_registry()
        assert registry2.get_mint_address("TEST") == "TestMint123"


class TestDefaultTokens:
    """Test that all default tokens are properly configured."""
    
    def test_all_default_tokens_have_required_fields(self):
        """Test that all default tokens have required fields."""
        for symbol, info in SOLANA_TOKENS.items():
            assert "mint" in info
            assert "decimals" in info
            assert "name" in info
            assert "symbol" in info
            assert info["symbol"] == symbol
    
    def test_default_tokens_count(self):
        """Test that we have the expected number of default tokens."""
        assert len(SOLANA_TOKENS) >= 10  # At least 10 tokens
    
    def test_usdc_mint_is_correct(self):
        """Test that USDC mint address is correct."""
        assert SOLANA_TOKENS["USDC"]["mint"] == "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
    
    def test_sol_mint_is_wrapped_sol(self):
        """Test that SOL mint is wrapped SOL address."""
        assert SOLANA_TOKENS["SOL"]["mint"] == "So11111111111111111111111111111111111111112"
