"""
Unit tests for BaseTradingAPI interface.

Tests that the abstract base class enforces the correct interface
and that implementations comply with the contract.
"""

import pytest
from abc import ABC
from src.backend.trading.base_trading_api import BaseTradingAPI
from src.backend.trading.types import OrderResult


class TestBaseTradingAPI:
    """Test suite for BaseTradingAPI abstract base class."""
    
    def test_is_abstract_base_class(self):
        """Test that BaseTradingAPI is an abstract base class."""
        assert issubclass(BaseTradingAPI, ABC)
    
    def test_cannot_instantiate_directly(self):
        """Test that BaseTradingAPI cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseTradingAPI()
    
    def test_has_required_abstract_methods(self):
        """Test that all required abstract methods are defined."""
        required_methods = [
            'place_buy_order',
            'place_sell_order',
            'place_take_profit',
            'place_stop_loss',
            'get_user_state',
            'get_current_price',
            'get_open_orders',
            'cancel_order',
            'cancel_all_orders',
            'get_recent_fills',
            'round_size'
        ]
        
        for method_name in required_methods:
            assert hasattr(BaseTradingAPI, method_name)
            method = getattr(BaseTradingAPI, method_name)
            assert callable(method)
    
    def test_has_optional_methods(self):
        """Test that optional methods are defined with defaults."""
        optional_methods = [
            'get_open_interest',
            'get_funding_rate'
        ]
        
        for method_name in optional_methods:
            assert hasattr(BaseTradingAPI, method_name)
            method = getattr(BaseTradingAPI, method_name)
            assert callable(method)


class MockTradingAPI(BaseTradingAPI):
    """Mock implementation for testing interface compliance."""
    
    async def place_buy_order(self, asset, amount, slippage=0.01, **kwargs):
        return OrderResult(success=True, filled_amount=amount)
    
    async def place_sell_order(self, asset, amount, slippage=0.01, **kwargs):
        return OrderResult(success=True, filled_amount=amount)
    
    async def place_take_profit(self, asset, is_buy, amount, tp_price):
        return OrderResult(success=True, order_id="tp_123")
    
    async def place_stop_loss(self, asset, is_buy, amount, sl_price):
        return OrderResult(success=True, order_id="sl_123")
    
    async def get_user_state(self):
        return {"balance": 1000.0, "total_value": 1000.0, "positions": []}
    
    async def get_current_price(self, asset):
        return 100.0
    
    async def get_open_orders(self):
        return []
    
    async def cancel_order(self, asset, order_id):
        return True
    
    async def cancel_all_orders(self, asset):
        return {"status": "ok", "cancelled_count": 0}
    
    async def get_recent_fills(self, limit=50):
        return []
    
    def round_size(self, asset, amount):
        return round(amount, 8)


class TestMockImplementation:
    """Test that mock implementation satisfies the interface."""
    
    @pytest.mark.asyncio
    async def test_can_instantiate_mock(self):
        """Test that a proper implementation can be instantiated."""
        api = MockTradingAPI()
        assert isinstance(api, BaseTradingAPI)
    
    @pytest.mark.asyncio
    async def test_place_buy_order_returns_order_result(self):
        """Test that place_buy_order returns OrderResult."""
        api = MockTradingAPI()
        result = await api.place_buy_order("BTC", 1.0)
        assert isinstance(result, OrderResult)
        assert result.success is True
    
    @pytest.mark.asyncio
    async def test_place_sell_order_returns_order_result(self):
        """Test that place_sell_order returns OrderResult."""
        api = MockTradingAPI()
        result = await api.place_sell_order("BTC", 1.0)
        assert isinstance(result, OrderResult)
        assert result.success is True
    
    @pytest.mark.asyncio
    async def test_get_user_state_returns_dict(self):
        """Test that get_user_state returns a dictionary."""
        api = MockTradingAPI()
        state = await api.get_user_state()
        assert isinstance(state, dict)
        assert "balance" in state
        assert "total_value" in state
        assert "positions" in state
    
    @pytest.mark.asyncio
    async def test_get_current_price_returns_float(self):
        """Test that get_current_price returns a float."""
        api = MockTradingAPI()
        price = await api.get_current_price("BTC")
        assert isinstance(price, float)
        assert price > 0
    
    @pytest.mark.asyncio
    async def test_optional_methods_return_none(self):
        """Test that optional methods return None by default."""
        api = MockTradingAPI()
        
        oi = await api.get_open_interest("BTC")
        assert oi is None
        
        funding = await api.get_funding_rate("BTC")
        assert funding is None
