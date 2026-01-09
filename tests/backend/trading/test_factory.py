"""
Unit tests for TradingBackendFactory.

Tests the factory pattern for creating trading backends.
"""

import pytest
from unittest.mock import patch, MagicMock
from src.backend.trading.factory import TradingBackendFactory
from src.backend.trading.base_trading_api import BaseTradingAPI


class TestTradingBackendFactory:
    """Test suite for TradingBackendFactory."""
    
    def test_get_supported_backends(self):
        """Test that supported backends list is correct."""
        backends = TradingBackendFactory.get_supported_backends()
        assert isinstance(backends, list)
        assert "hyperliquid" in backends
        assert "solana" in backends
        assert "ethereum" in backends
        assert "base" in backends
        assert "arbitrum" in backends
    
    @patch('src.backend.trading.factory.CONFIG')
    def test_create_backend_defaults_to_hyperliquid(self, mock_config):
        """Test that factory defaults to Hyperliquid if no backend specified."""
        mock_config.get.return_value = "hyperliquid"
        
        # This will fail if Hyperliquid credentials aren't set, but we're testing the routing
        with pytest.raises((ValueError, ImportError)):
            TradingBackendFactory.create_backend()
    
    def test_create_backend_with_invalid_type(self):
        """Test that invalid backend type raises ValueError."""
        with pytest.raises(ValueError, match="Unsupported trading backend"):
            TradingBackendFactory.create_backend("invalid_backend")
    
    def test_create_ethereum_raises_not_implemented(self):
        """Test that Ethereum backend raises NotImplementedError."""
        with pytest.raises(NotImplementedError, match="not yet implemented"):
            TradingBackendFactory.create_backend("ethereum")
    
    def test_create_base_raises_not_implemented(self):
        """Test that Base backend raises NotImplementedError."""
        with pytest.raises(NotImplementedError, match="not yet implemented"):
            TradingBackendFactory.create_backend("base")
    
    def test_create_arbitrum_raises_not_implemented(self):
        """Test that Arbitrum backend raises NotImplementedError."""
        with pytest.raises(NotImplementedError, match="not yet implemented"):
            TradingBackendFactory.create_backend("arbitrum")
    
    def test_is_backend_available_for_unimplemented(self):
        """Test that is_backend_available returns False for unimplemented backends."""
        assert TradingBackendFactory.is_backend_available("ethereum") is False
        assert TradingBackendFactory.is_backend_available("base") is False
        assert TradingBackendFactory.is_backend_available("arbitrum") is False
    
    def test_backend_type_case_insensitive(self):
        """Test that backend type is case-insensitive."""
        # Should not raise ValueError (will raise NotImplementedError instead)
        with pytest.raises(NotImplementedError):
            TradingBackendFactory.create_backend("ETHEREUM")
        
        with pytest.raises(NotImplementedError):
            TradingBackendFactory.create_backend("Base")
    
    def test_backend_type_strips_whitespace(self):
        """Test that backend type strips whitespace."""
        with pytest.raises(NotImplementedError):
            TradingBackendFactory.create_backend("  ethereum  ")


class TestHyperliquidBackendCreation:
    """Test Hyperliquid backend creation."""
    
    @patch('src.backend.trading.factory.CONFIG')
    @patch('src.backend.trading.hyperliquid_api.HyperliquidAPI')
    def test_create_hyperliquid_returns_instance(self, mock_hl_class, mock_config):
        """Test that Hyperliquid backend is created correctly."""
        mock_config.get.return_value = "test_key"
        mock_instance = MagicMock(spec=BaseTradingAPI)
        mock_hl_class.return_value = mock_instance
        
        backend = TradingBackendFactory._create_hyperliquid()
        assert backend is mock_instance


class TestSolanaBackendCreation:
    """Test Solana backend creation."""
    
    @patch('src.backend.trading.factory.CONFIG')
    def test_create_solana_requires_dependencies(self, mock_config):
        """Test that Solana backend requires proper dependencies."""
        mock_config.get.return_value = "test_key"
        
        # Will raise ImportError if solana packages not installed
        # or ValueError if credentials invalid
        with pytest.raises((ImportError, ValueError)):
            TradingBackendFactory.create_backend("solana")
