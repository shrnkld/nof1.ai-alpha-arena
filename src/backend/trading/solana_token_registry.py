"""
Solana token registry for mapping asset symbols to mint addresses.

This module provides a centralized registry of common Solana tokens
and their mint addresses, making it easy to trade using familiar symbols
like "SOL", "USDC", etc.
"""

from typing import Dict, Optional
import logging


# Common Solana token mint addresses
SOLANA_TOKENS: Dict[str, Dict[str, any]] = {
    "SOL": {
        "mint": "So11111111111111111111111111111111111111112",  # Wrapped SOL
        "decimals": 9,
        "name": "Solana",
        "symbol": "SOL"
    },
    "USDC": {
        "mint": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
        "decimals": 6,
        "name": "USD Coin",
        "symbol": "USDC"
    },
    "USDT": {
        "mint": "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB",
        "decimals": 6,
        "name": "Tether USD",
        "symbol": "USDT"
    },
    "BONK": {
        "mint": "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
        "decimals": 5,
        "name": "Bonk",
        "symbol": "BONK"
    },
    "JUP": {
        "mint": "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN",
        "decimals": 6,
        "name": "Jupiter",
        "symbol": "JUP"
    },
    "RAY": {
        "mint": "4k3Dyjzvzp8eMZWUXbBCjEvwSkkk59S5iCNLY3QrkX6R",
        "decimals": 6,
        "name": "Raydium",
        "symbol": "RAY"
    },
    "ORCA": {
        "mint": "orcaEKTdK7LKz57vaAYr9QeNsVEPfiu6QeMU1kektZE",
        "decimals": 6,
        "name": "Orca",
        "symbol": "ORCA"
    },
    "MNGO": {
        "mint": "MangoCzJ36AjZyKwVj3VnYU4GTonjfVEnJmvvWaxLac",
        "decimals": 6,
        "name": "Mango",
        "symbol": "MNGO"
    },
    "WIF": {
        "mint": "EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm",
        "decimals": 6,
        "name": "dogwifhat",
        "symbol": "WIF"
    },
    "PYTH": {
        "mint": "HZ1JovNiVvGrGNiiYvEozEVgZ58xaU3RKwX8eACQBCt3",
        "decimals": 6,
        "name": "Pyth Network",
        "symbol": "PYTH"
    }
}


class SolanaTokenRegistry:
    """
    Registry for Solana token information.
    
    Provides methods to look up token mint addresses, decimals,
    and other metadata by symbol.
    """
    
    def __init__(self):
        """Initialize token registry."""
        self.tokens = SOLANA_TOKENS.copy()
        self.logger = logging.getLogger(__name__)
    
    def get_mint_address(self, symbol: str) -> Optional[str]:
        """
        Get mint address for a token symbol.
        
        Args:
            symbol: Token symbol (e.g., "SOL", "USDC")
            
        Returns:
            Mint address as string, or None if not found
        """
        symbol = symbol.upper()
        token_info = self.tokens.get(symbol)
        
        if token_info:
            return token_info["mint"]
        
        # If symbol looks like a mint address (base58), return as-is
        if len(symbol) >= 32 and len(symbol) <= 44:
            self.logger.info(f"Treating {symbol} as mint address")
            return symbol
        
        self.logger.warning(f"Token {symbol} not found in registry")
        return None
    
    def get_decimals(self, symbol: str) -> int:
        """
        Get decimal places for a token.
        
        Args:
            symbol: Token symbol (e.g., "SOL", "USDC")
            
        Returns:
            Number of decimal places (default: 9 if not found)
        """
        symbol = symbol.upper()
        token_info = self.tokens.get(symbol)
        
        if token_info:
            return token_info["decimals"]
        
        # Default to 9 decimals (SOL standard)
        return 9
    
    def get_token_info(self, symbol: str) -> Optional[Dict]:
        """
        Get full token information.
        
        Args:
            symbol: Token symbol (e.g., "SOL", "USDC")
            
        Returns:
            Dictionary with token info, or None if not found
        """
        symbol = symbol.upper()
        return self.tokens.get(symbol)
    
    def add_token(
        self,
        symbol: str,
        mint: str,
        decimals: int,
        name: str
    ):
        """
        Add a custom token to the registry.
        
        Args:
            symbol: Token symbol
            mint: Mint address
            decimals: Number of decimal places
            name: Full token name
        """
        symbol = symbol.upper()
        self.tokens[symbol] = {
            "mint": mint,
            "decimals": decimals,
            "name": name,
            "symbol": symbol
        }
        self.logger.info(f"Added token {symbol} to registry")
    
    def get_all_symbols(self) -> list[str]:
        """
        Get list of all registered token symbols.
        
        Returns:
            List of token symbols
        """
        return list(self.tokens.keys())
    
    def amount_to_lamports(self, symbol: str, amount: float) -> int:
        """
        Convert human-readable amount to lamports/base units.
        
        Args:
            symbol: Token symbol
            amount: Amount in human-readable format (e.g., 1.5 SOL)
            
        Returns:
            Amount in lamports/base units
        """
        decimals = self.get_decimals(symbol)
        return int(amount * (10 ** decimals))
    
    def lamports_to_amount(self, symbol: str, lamports: int) -> float:
        """
        Convert lamports/base units to human-readable amount.
        
        Args:
            symbol: Token symbol
            lamports: Amount in lamports/base units
            
        Returns:
            Amount in human-readable format
        """
        decimals = self.get_decimals(symbol)
        return lamports / (10 ** decimals)


# Global registry instance
_registry = None


def get_token_registry() -> SolanaTokenRegistry:
    """
    Get global token registry instance (singleton).
    
    Returns:
        SolanaTokenRegistry instance
    """
    global _registry
    if _registry is None:
        _registry = SolanaTokenRegistry()
    return _registry
