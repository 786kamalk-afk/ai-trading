from __future__ import annotations
from typing import Any, Dict, Optional
from core.events import OrderIntent, new_id
from ai.feature_store import RollingFeatureComputer
from ai.model_manager import ModelManager
from ai.llm_interface import get_llm_adapter
from ai.risk_gates import gate_pretrade, AccountSnapshot, RiskError
import logging

# Set up logging
logger = logging.getLogger(__name__)

class DecisionMaker:
    def __init__(self, model_manager: ModelManager):
        self.model_manager = model_manager
        self.llm = get_llm_adapter()
        self.featureer = RollingFeatureComputer()
        logger.info("DecisionMaker initialized")

    async def decide_from_price(self, symbol: str, price: float, account: AccountSnapshot) -> Dict[str, Any]:
        try:
            # Update features with current price
            self.featureer.update(price)
            feats = self.featureer.features()
            
            # Get prediction from model manager if available
            score = await self._get_model_score(symbol, price, feats)
            
            # Calculate position size based on risk management
            desired_notional = account.capital * 0.02 * score
            
            try:
                # Check if trade passes risk gates
                gate_pretrade(account, desired_notional)
            except RiskError as e:
                logger.warning(f"Trade blocked by risk gate: {str(e)}")
                return {
                    "decision": "blocked", 
                    "reason": str(e), 
                    "score": score, 
                    "feats": feats,
                    "symbol": symbol,
                    "price": price
                }
            
            # Generate explanation for the decision
            explanation = await self._generate_explanation(symbol, price, score, feats)
            
            # Create order intent
            order = OrderIntent(
                id=new_id(), 
                symbol=symbol, 
                qty=round(desired_notional / price, 2), 
                side="BUY" if score > 0.5 else "SELL", 
                price=None, 
                type="MARKET", 
                meta={
                    "score": score, 
                    "explanation": explanation,
                    "features": feats
                }
            )
            
            logger.info(f"Decision made: {order.side} {symbol} at {price}")
            return {
                "decision": "ok", 
                "order": order, 
                "explanation": explanation, 
                "score": score,
                "features": feats
            }
            
        except Exception as e:
            logger.error(f"Error in decision making: {str(e)}")
            return {
                "decision": "error",
                "reason": str(e),
                "symbol": symbol,
                "price": price
            }

    async def _get_model_score(self, symbol: str, price: float, features: Dict[str, Any]) -> float:
        """Get prediction score from model manager with fallback logic"""
        try:
            # Try to get prediction from model manager
            if hasattr(self.model_manager, 'predict'):
                return await self.model_manager.predict(symbol, price, features)
            else:
                # Fallback to simple logic if model manager doesn't have predict method
                return 0.7 if price > features.get("ma_8", price) else 0.3
        except Exception as e:
            logger.warning(f"Model prediction failed: {str(e)}, using fallback")
            # Fallback to simple scoring logic
            return 0.7 if price > features.get("ma_8", price) else 0.3

    async def _generate_explanation(self, symbol: str, price: float, score: float, features: Dict[str, Any]) -> str:
        """Generate explanation for the trading decision"""
        prompt = f"""
        Explain trading decision for {symbol} at price {price} with score {score}.
        Features: {features}
        The score ranges from 0 to 1, where >0.5 indicates BUY and <=0.5 indicates SELL.
        Provide a concise explanation focusing on the key factors influencing this decision.
        """
        
        try:
            return await self.llm.explain(prompt)
        except Exception as e:
            logger.error(f"LLM explanation failed: {str(e)}")
            # Fallback explanation
            if score > 0.5:
                return f"BUY signal for {symbol} at {price} based on model score {score:.2f}"
            else:
                return f"SELL signal for {symbol} at {price} based on model score {score:.2f}"