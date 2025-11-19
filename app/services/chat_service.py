"""Service layer for AI chat functionality"""
import logging
import asyncio
from typing import AsyncGenerator, Optional
import openai

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class ChatService:
    """Service for AI chat streaming functionality"""
    
    def __init__(self):
        self.openai_api_key = settings.OPENAI_API_KEY
        self.model = settings.OPENAI_MODEL
        
        # Initialize OpenAI client if API key is available
        if self.openai_api_key:
            openai.api_key = self.openai_api_key
            self.use_real_api = True
            logger.info("ChatService initialized with OpenAI API")
        else:
            self.use_real_api = False
            logger.info("ChatService initialized in simulation mode (no OpenAI API key)")
    
    async def stream_chat_response(self, message: str) -> AsyncGenerator[str, None]:
        """
        Stream chat response from AI coach.
        
        Args:
            message: User message
            
        Yields:
            Chunks of AI response text
        """
        logger.info(f"Processing chat message: {message[:50]}...")
        
        try:
            if self.use_real_api:
                async for chunk in self._stream_openai_response(message):
                    yield chunk
            else:
                async for chunk in self._simulate_streaming_response(message):
                    yield chunk
        except Exception as e:
            logger.error(f"Error in chat streaming: {str(e)}", exc_info=True)
            yield f"Error: {str(e)}"
    
    async def _stream_openai_response(self, message: str) -> AsyncGenerator[str, None]:
        """
        Stream response from real OpenAI API.
        
        Args:
            message: User message
            
        Yields:
            Chunks of OpenAI response
        """
        try:
            client = openai.AsyncOpenAI(api_key=self.openai_api_key)
            
            system_prompt = (
                "You are an expert AI fitness coach. Provide personalized, "
                "actionable advice on workouts, nutrition, and fitness goals. "
                "Be encouraging, knowledgeable, and concise."
            )
            
            stream = await client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ],
                stream=True,
                temperature=0.7,
                max_tokens=500,
            )
            
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except openai.APITimeoutError:
            logger.error("OpenAI API timeout")
            yield "Error: Request timed out. Please try again."
        except openai.APIError as e:
            logger.error(f"OpenAI API error: {str(e)}")
            yield f"Error: API error occurred. Please try again later."
        except Exception as e:
            logger.error(f"Unexpected error in OpenAI streaming: {str(e)}")
            yield f"Error: {str(e)}"
    
    async def _simulate_streaming_response(self, message: str) -> AsyncGenerator[str, None]:
        """
        Simulate streaming response for demo purposes (no OpenAI API key).
        
        Args:
            message: User message
            
        Yields:
            Simulated chunks of AI response
        """
        # Generate contextual response based on user message keywords
        response = self._generate_simulated_response(message)
        
        # Split into words and stream with delays to simulate typing
        words = response.split()
        
        for i, word in enumerate(words):
            # Add space before word (except first word)
            chunk = f" {word}" if i > 0 else word
            yield chunk
            # Simulate typing delay
            await asyncio.sleep(0.05)
    
    def _generate_simulated_response(self, message: str) -> str:
        """
        Generate a contextual simulated response based on message content.
        
        Args:
            message: User message
            
        Returns:
            Simulated AI coach response
        """
        message_lower = message.lower()
        
        # Contextual responses based on keywords
        if "lose" in message_lower and ("weight" in message_lower or "fat" in message_lower):
            return (
                "Great goal! To lose fat effectively, I recommend: "
                "1) Combine cardio (3-4x/week) with strength training (2-3x/week) "
                "2) Maintain a moderate calorie deficit (300-500 cal/day) "
                "3) Prioritize protein intake (0.8-1g per lb bodyweight) "
                "4) Stay consistent and get adequate sleep (7-9 hours). "
                "Remember, sustainable fat loss is typically 1-2 lbs per week. "
                "Would you like a sample workout plan?"
            )
        elif "gain" in message_lower and "muscle" in message_lower:
            return (
                "Excellent! Building muscle requires: "
                "1) Progressive strength training 3-5x/week focusing on compound movements "
                "2) Caloric surplus of 200-500 calories daily "
                "3) High protein intake (0.8-1.2g per lb bodyweight) "
                "4) Adequate recovery between sessions. "
                "Focus on exercises like squats, deadlifts, bench press, and rows. "
                "Aim to increase weight or reps progressively each week."
            )
        elif "cardio" in message_lower:
            return (
                "Cardio is great for cardiovascular health and endurance! "
                "I recommend varying your cardio: "
                "- LISS (Low Intensity Steady State): 30-45 min at conversational pace "
                "- HIIT (High Intensity Interval Training): 15-20 min with work/rest intervals "
                "Aim for 150 minutes of moderate or 75 minutes of vigorous cardio per week. "
                "Mix it up with running, cycling, swimming, or rowing to prevent boredom."
            )
        elif "diet" in message_lower or "nutrition" in message_lower:
            return (
                "Nutrition is 70% of the fitness equation! Here are key principles: "
                "1) Eat whole, minimally processed foods "
                "2) Balance macros: protein, healthy fats, complex carbs "
                "3) Stay hydrated (aim for 8-10 glasses of water daily) "
                "4) Meal prep to stay consistent "
                "5) Don't restrict too much - allow occasional treats. "
                "Remember, consistency beats perfection!"
            )
        else:
            return (
                "I'm here to help you achieve your fitness goals! "
                "As your AI fitness coach, I can provide guidance on: "
                "- Workout programming and exercise selection "
                "- Nutrition and meal planning strategies "
                "- Fat loss and muscle building approaches "
                "- Recovery and injury prevention "
                "What specific aspect of fitness would you like to focus on today?"
            )
