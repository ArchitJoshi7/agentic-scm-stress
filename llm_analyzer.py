import os
import requests
from dotenv import load_dotenv

load_dotenv()

class LLMAnalyzer:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("NVIDIA_API_KEY", "")
        self.invoke_url = "https://integrate.api.nvidia.com/v1/chat/completions"
        self.model = "mistralai/mistral-large-3-675b-instruct-2512"

    def generate_analysis(self, scenario_inputs: dict, simulation_results: dict) -> str:
        if not self.api_key:
            return "⚠️ Please provide an NVIDIA API Key to view AI analysis."
            
        system_prompt = (
            "You are an Industrial Risk Analyst AI. Your job is to analyze manufacturing simulation "
            "results based on stress scenarios, explain operational risks, identify bottlenecks, and "
            "suggest mitigation strategies in a concise manner. Do not mention that you are an AI. "
            "Use bullet points and keep it actionable."
        )
        
        user_prompt = f"""
        Scenario Inputs:
        - Machine Downtime: {scenario_inputs.get('machine_downtime_days', 0)} days
        - Supplier Delay: {scenario_inputs.get('supplier_delay_days', 0)} days
        - Demand Spike: {scenario_inputs.get('demand_spike_pct', 0.0)}%
        - Worker Absenteeism: {scenario_inputs.get('worker_absenteeism_pct', 0.0)}%
        - Defect Rate: {scenario_inputs.get('defect_rate_pct', 0.0)}%
        - Logistics Delay: {scenario_inputs.get('logistics_delay_days', 0)} days

        Simulation Results (30-day horizon):
        - Total Demand: {simulation_results['summary']['total_demand']} units
        - Total Produced: {simulation_results['summary']['total_produced']} units
        - Total Defective (scrapped): {simulation_results['summary']['total_defective']} units
        - Delayed Orders: {simulation_results['summary']['total_delayed_orders']} units
        - Production Loss (due to constraints): {simulation_results['summary']['total_production_loss']} units
        - Demand Unmet Days (stockout): {simulation_results['summary']['stockout_days']} days

        Please provide a concise risk analysis and mitigation plan based on these metrics.
        """
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "max_tokens": 500,
            "temperature": 0.7,
            "top_p": 1.00,
            "frequency_penalty": 0.00,
            "presence_penalty": 0.00,
            "stream": False
        }
        
        try:
            response = requests.post(self.invoke_url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            return f"Error communicating with LLM API: {str(e)}"
