"""
OpenRouter API client for AI-powered document analysis and comparison.
Provides intelligent analysis of differences between documents using various AI models.
"""

import os
import json
import requests
from typing import Dict, List, Optional, Any
import streamlit as st

class OpenRouterClient:
    def __init__(self):
        """Initialize OpenRouter client."""
        self.base_url = "https://openrouter.ai/api/v1"
        self.api_key = None
        self.available_models = [
            {
                "id": "openai/gpt-4o-mini",
                "name": "GPT-4o Mini",
                "description": "Fast and cost-effective for document analysis",
                "cost": "Low"
            },
            {
                "id": "openai/gpt-4o",
                "name": "GPT-4o",
                "description": "Advanced reasoning for complex document comparisons",
                "cost": "Medium"
            },
            {
                "id": "anthropic/claude-3.5-sonnet",
                "name": "Claude 3.5 Sonnet",
                "description": "Excellent for detailed text analysis",
                "cost": "Medium"
            },
            {
                "id": "google/gemini-pro-1.5",
                "name": "Gemini Pro 1.5",
                "description": "Good for multilingual document analysis",
                "cost": "Medium"
            }
        ]
        self._load_api_key()
    
    def _load_api_key(self):
        """Load API key from environment or session state."""
        # Try environment variable first
        self.api_key = os.getenv('OPENROUTER_API_KEY')
        
        # Then try session state
        if not self.api_key and hasattr(st, 'session_state'):
            self.api_key = st.session_state.get('openrouter_api_key')
    
    def set_api_key(self, api_key: str):
        """Set the API key for OpenRouter."""
        self.api_key = api_key
        if hasattr(st, 'session_state'):
            st.session_state.openrouter_api_key = api_key
    
    def is_configured(self) -> bool:
        """Check if the client is properly configured with an API key."""
        return self.api_key is not None and len(self.api_key.strip()) > 0
    
    def get_available_models(self) -> List[Dict]:
        """Get list of available models for document analysis."""
        return self.available_models
    
    def analyze_document_differences(
        self, 
        doc1_text: str, 
        doc2_text: str, 
        languages: List[str] = None,
        model: str = "openai/gpt-4o-mini",
        analysis_type: str = "comprehensive"
    ) -> Dict[str, Any]:
        """
        Analyze differences between two documents using AI.
        
        Args:
            doc1_text: Text from first document
            doc2_text: Text from second document
            languages: List of detected languages in the documents
            model: OpenRouter model to use
            analysis_type: Type of analysis (comprehensive, summary, legal, technical)
        
        Returns:
            Dictionary containing AI analysis results
        """
        if not self.is_configured():
            raise ValueError("OpenRouter API key not configured")
        
        # Prepare the analysis prompt based on type and languages
        prompt = self._build_analysis_prompt(
            doc1_text, doc2_text, languages, analysis_type
        )
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://polyglot-pdf-diff.replit.app",
                    "X-Title": "Polyglot PDF Diff"
                },
                json={
                    "model": model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are an expert document analyst specializing in multilingual text comparison and analysis."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.1,
                    "max_tokens": 4000
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                return self._parse_ai_response(result)
            else:
                error_msg = f"OpenRouter API error: {response.status_code}"
                if response.text:
                    error_msg += f" - {response.text}"
                raise Exception(error_msg)
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request failed: {str(e)}")
    
    def _build_analysis_prompt(
        self, 
        doc1_text: str, 
        doc2_text: str, 
        languages: List[str], 
        analysis_type: str
    ) -> str:
        """Build the analysis prompt based on documents and requirements."""
        
        # Truncate texts if too long (to fit within token limits)
        max_text_length = 8000  # Conservative limit
        if len(doc1_text) > max_text_length:
            doc1_text = doc1_text[:max_text_length] + "... (truncated)"
        if len(doc2_text) > max_text_length:
            doc2_text = doc2_text[:max_text_length] + "... (truncated)"
        
        language_info = ""
        if languages:
            language_names = [f"{lang}" for lang in languages]
            language_info = f"The documents contain text in: {', '.join(language_names)}. "
        
        if analysis_type == "comprehensive":
            analysis_instruction = """
            Provide a comprehensive analysis including:
            1. **Key Differences**: Major changes in content, structure, or meaning
            2. **Content Analysis**: What was added, removed, or modified
            3. **Significance Assessment**: Impact and importance of changes
            4. **Language-Specific Notes**: Any language-specific observations
            5. **Recommendations**: Suggested actions or considerations
            """
        elif analysis_type == "summary":
            analysis_instruction = """
            Provide a concise summary focusing on:
            1. **Main Changes**: The most important differences
            2. **Impact**: Overall significance of the changes
            3. **Key Takeaways**: Essential points to know
            """
        elif analysis_type == "legal":
            analysis_instruction = """
            Provide a legal-focused analysis including:
            1. **Legal Implications**: Changes that may have legal significance
            2. **Compliance Issues**: Potential regulatory or compliance impacts
            3. **Risk Assessment**: Legal risks introduced by changes
            4. **Clause Analysis**: Specific clauses or terms that changed
            """
        elif analysis_type == "technical":
            analysis_instruction = """
            Provide a technical analysis focusing on:
            1. **Technical Changes**: Specifications, procedures, or technical content
            2. **Implementation Impact**: How changes affect implementation
            3. **Version Differences**: Technical version or update differences
            4. **Standards Compliance**: Impact on technical standards
            """
        else:
            analysis_instruction = "Provide a detailed analysis of the differences between these documents."
        
        prompt = f"""
        {language_info}Please analyze the differences between these two documents:

        **DOCUMENT 1:**
        {doc1_text}

        **DOCUMENT 2:**
        {doc2_text}

        {analysis_instruction}

        Please format your response in clear sections with appropriate headings. If the documents are in multiple languages, please note any language-specific changes or differences. Be specific about changes and provide context for their significance.
        """
        
        return prompt
    
    def _parse_ai_response(self, response: Dict) -> Dict[str, Any]:
        """Parse the AI response and extract useful information."""
        try:
            content = response['choices'][0]['message']['content']
            
            # Extract usage information if available
            usage = response.get('usage', {})
            model_used = response.get('model', 'unknown')
            
            return {
                'analysis': content,
                'model_used': model_used,
                'tokens_used': usage.get('total_tokens', 0),
                'prompt_tokens': usage.get('prompt_tokens', 0),
                'completion_tokens': usage.get('completion_tokens', 0),
                'success': True
            }
        except (KeyError, IndexError) as e:
            return {
                'analysis': "Failed to parse AI response",
                'error': str(e),
                'success': False
            }
    
    def get_analysis_types(self) -> List[Dict[str, str]]:
        """Get available analysis types."""
        return [
            {
                "id": "comprehensive",
                "name": "Comprehensive Analysis",
                "description": "Detailed analysis covering all aspects of the differences"
            },
            {
                "id": "summary", 
                "name": "Summary Analysis",
                "description": "Concise overview of the main changes"
            },
            {
                "id": "legal",
                "name": "Legal Analysis", 
                "description": "Focus on legal implications and compliance issues"
            },
            {
                "id": "technical",
                "name": "Technical Analysis",
                "description": "Focus on technical specifications and implementation details"
            }
        ]
    
    def estimate_cost(self, text_length: int, model: str) -> str:
        """Estimate the cost for analysis (rough estimate)."""
        # This is a rough estimation - actual costs may vary
        token_estimate = text_length // 4  # Rough tokens estimation
        
        cost_estimates = {
            "openai/gpt-4o-mini": token_estimate * 0.000001,  # Very rough estimate
            "openai/gpt-4o": token_estimate * 0.00001,
            "anthropic/claude-3.5-sonnet": token_estimate * 0.000005,
            "google/gemini-pro-1.5": token_estimate * 0.000003,
        }
        
        estimated_cost = cost_estimates.get(model, token_estimate * 0.000005)
        
        if estimated_cost < 0.001:
            return "< $0.001"
        elif estimated_cost < 0.01:
            return f"~${estimated_cost:.3f}"
        else:
            return f"~${estimated_cost:.2f}"

# Global instance
openrouter_client = OpenRouterClient()