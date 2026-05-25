# Manufacturing Stress Testing Platform

A modern, full-stack web application for simulating operational disruptions in manufacturing environments and generating AI-powered risk analysis recommendations.

## Overview

The **Manufacturing Stress Testing Platform** allows operations managers, supply chain specialists, and manufacturing engineers to:

- **Simulate** real-world stress scenarios (machine downtime, supplier delays, demand spikes, worker absenteeism, defect rates, logistics delays)
- **Visualize** supply chain dynamics through interactive charts (demand vs. production, inventory trends)
- **Analyze** operational risks using AI-powered recommendations from NVIDIA's Mistral AI
- **Make data-driven decisions** to strengthen manufacturing resilience

## Key Features

### 1. **Interactive Scenario Builder**
Configure six stress parameters with intuitive sliders:
- **Machine Downtime**: Days of complete production halt
- **Supplier Delay**: Additional days added to supplier lead times
- **Demand Spike**: Percentage increase/decrease in customer demand
- **Worker Absenteeism**: Effective capacity reduction due to staffing issues
- **Defect Rate**: Percentage of units scrapped due to manufacturing defects
- **Logistics Delay**: Days before finished goods can be shipped

### 2. **Real-Time Simulation**
- 30-day forward simulation horizon
- Tracks 7 metrics daily: demand, produced units, defective units, fulfilled units, raw metal stock, circuit board stock, finished goods stock
- Respects multi-tier inventory constraints (raw materials → production → finished goods)
- Accounts for supplier arrivals, machine availability, and workforce capacity

### 3. **Operational Metrics Dashboard**
Displays key performance indicators with visual health indicators:
- **Total Demand** vs. **Total Produced** (green for healthy supply)
- **Defective Units** (yellow for moderate, red for critical)
- **Delayed Orders** & **Stockout Days** (zero is ideal)
- **Production Loss** (units lost due to capacity constraints)
- **Final Raw Metal Stock** (inventory health check)

### 4. **Visual Analytics**
Two interactive Chart.js-powered graphs:
- **Demand vs. Production vs. Fulfillment**: Line chart showing real-time gaps and recovery
- **Inventory Levels**: Multi-series tracking of raw materials, circuit boards, and finished goods

### 5. **AI-Powered Risk Analysis**
Leverages **NVIDIA Mistral Large LLM** to analyze simulation results and provide:
- Risk identification (bottlenecks, vulnerability points)
- Impact assessment (customer fulfillment gaps, inventory risks)
- Actionable mitigation strategies (buffer stock levels, supplier diversification, etc.)

## Technology Stack

### Backend
- **Framework**: FastAPI (Python)
- **Web Server**: Uvicorn
- **Data Processing**: Pandas, NumPy
- **AI Analysis**: NVIDIA API (Mistral LLM)
- **Environment Management**: python-dotenv

### Frontend
- **HTML5, CSS3, JavaScript** (vanilla, no frameworks)
- **Charting**: Chart.js 4.4
- **Styling**: Custom CSS with glassmorphism and dark theme

### Infrastructure
- **Python 3.12.2** virtual environment
- **CSV-based data** (machines, suppliers, inventory, baseline demand)

## Project Structure

```
manufacturing-stress-testing/
├── main.py                          # FastAPI app entry point
├── app.py                           # Alternative app entry (optional)
├── streamlit_app.py                 # Streamlit alternative (optional)
├── requirements.txt                 # Python dependencies
├── .env                             # Environment variables (NVIDIA_API_KEY)
│
├── src/
│   ├── simulation.py                # Manufacturing simulation engine
│   └── llm_analyzer.py              # NVIDIA LLM integration
│
├── static/
│   ├── index.html                   # Single-page HTML
│   ├── script.js                    # Interactive UI & API calls
│   └── styles.css                   # Dark theme, responsive design
│
├── data/
│   ├── machines.csv                 # Machine specs (daily capacity, downtime)
│   ├── suppliers.csv                # Supplier lead times
│   ├── inventory.csv                # Current stock levels
│   └── baseline_demand.csv          # 30-day demand forecast
│
├── scripts/
│   └── generate_synthetic_data.py   # Data generation utility
│
└── README.md                         # This file
```

## Installation & Setup

### Prerequisites
- Python 3.10 or higher
- NVIDIA API key (for AI analysis feature) — [Get it here](https://build.nvidia.com)

### 1. Clone & Install Dependencies

```bash
cd manufacturing-stress-testing
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the project root:

```env
NVIDIA_API_KEY=your_nvidia_api_key_here
```

### 3. Run the Server

```bash
python main.py
```

Or manually start uvicorn:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The app will be available at **http://localhost:8000**.

## Usage

### Running a Simulation

1. **Open the web interface** at http://localhost:8000
2. **Adjust stress parameters** using the sidebar sliders
3. **Click "Run Simulation"** to execute the 30-day stress test
4. **Review results**:
   - Summary metrics card
   - Demand vs. production charts
   - Inventory trend chart
   - AI-powered risk analysis

### Example Scenarios

#### Scenario 1: Supplier Crisis
- Machine Downtime: 0 days
- Supplier Delay: **15 days**
- Demand Spike: 20%
- Worker Absenteeism: 0%
- Defect Rate: 0%
- Logistics Delay: 0 days

**Expected Outcome**: Inventory depletion, delayed orders, need for safety stock strategy.

#### Scenario 2: Perfect Storm
- Machine Downtime: **5 days**
- Supplier Delay: **10 days**
- Demand Spike: **50%**
- Worker Absenteeism: **20%**
- Defect Rate: **10%**
- Logistics Delay: **3 days**

**Expected Outcome**: Critical capacity constraints, significant unfulfilled demand, comprehensive mitigation needed.

## API Documentation

### POST `/api/simulate`

Runs a manufacturing simulation with given parameters.

**Request Body**:
```json
{
  "machine_downtime_days": 0,
  "supplier_delay_days": 0,
  "demand_spike_pct": 0.0,
  "worker_absenteeism_pct": 0.0,
  "defect_rate_pct": 0.0,
  "logistics_delay_days": 0
}
```

**Response**:
```json
{
  "results": {
    "summary": {
      "total_demand": 3000,
      "total_produced": 2800,
      "total_defective": 50,
      "total_delayed_orders": 200,
      "total_production_loss": 100,
      "final_raw_metal": 500,
      "stockout_days": 3
    },
    "daily_logs": [
      {
        "day": 1,
        "demand": 100,
        "produced": 95,
        "defective": 2,
        "fulfilled": 95,
        "raw_metal_stock": 2900,
        "circuit_board_stock": 2900,
        "finished_goods_stock": 5
      },
      ...
    ]
  },
  "analysis": "AI-generated risk analysis and mitigation recommendations..."
}
```

### GET `/`

Returns the main HTML page (index.html).

## Data Files

### machines.csv
| machine_id | machine_name | daily_capacity |
|-----------|-------------|----------------|
| M1        | Assembly Line A | 100 |
| M2        | Assembly Line B | 95 |
| M3        | QA Station | 120 |

### suppliers.csv
| supplier_id | supplier_name | lead_time_days |
|-----------|----------|----------|
| S1        | Global Metals Inc | 7 |
| S2        | ElectroSupply Co | 10 |

### inventory.csv
| item_id | item_name | current_stock | min_stock |
|---------|----------|----------|----------|
| Raw_Metal | Raw Metal Ingots | 3000 | 500 |
| Circuit_Boards | Circuit Boards | 3000 | 1000 |
| Finished_Goods | Finished Goods | 100 | 100 |

### baseline_demand.csv
30 rows of daily demand forecasts:
| day | demand |
|-----|--------|
| 1 | 95 |
| 2 | 102 |
| ... | ... |

## Simulation Algorithm

The simulation engine implements a **daily inventory-driven model**:

1. **Supplier Arrivals**: Check if raw materials arrive based on lead times + delays
2. **Capacity Check**: Determine daily production capacity (affected by downtime & absenteeism)
3. **Resource Constraints**: Production limited by min(capacity, raw_metal, circuit_boards)
4. **Quality Loss**: Apply defect rate to produced units
5. **Demand Fulfillment**: Fulfill orders from finished goods stock; track unfulfilled demand
6. **Inventory Update**: Decrement materials consumed, increment finished goods
7. **Metrics Tracking**: Log daily state for visualization

## Configuration & Customization

### Changing Simulation Horizon
Edit `src/simulation.py`, line ~50:
```python
for day in range(1, 31):  # Change 31 to desired number of days + 1
```

### Adjusting Slider Ranges
Edit `static/index.html`, update the `max` attribute of range inputs:
```html
<input type="range" id="machine_downtime" min="0" max="30" value="0" />
```

### Adding New Stress Parameters
1. Add field to `src/simulation.py` → `run()` method
2. Add slider to `static/index.html`
3. Add value display span & JavaScript event listener in `static/script.js`
4. Update API request payload

## AI Analysis Formatting

The AI analysis response is intelligently formatted into:
- **Paragraphs**: For narrative insights
- **Lists**: For bullet-point recommendations
- **Headings**: For section titles (detected via `#` markers)
- **JSON Objects**: For structured data (auto-detected and pretty-printed)

## Troubleshooting

### "Synthetic data not generated" Error
Run the data generation script:
```bash
python scripts/generate_synthetic_data.py
```

### AI Analysis Shows Placeholder
1. Verify your `.env` file contains a valid `NVIDIA_API_KEY`
2. Check your API key quota on the NVIDIA dashboard
3. Ensure internet connectivity to `https://integrate.api.nvidia.com`

### Port Already in Use
Change the port when starting the server:
```bash
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

## Performance Considerations

- **Simulation Speed**: 30-day simulation typically completes in < 100ms
- **Chart Rendering**: Interactive charts render in < 200ms
- **API Call Latency**: NVIDIA Mistral API response: 1-3 seconds (network-dependent)

## Future Enhancements

- [ ] Multi-facility simulation (geographical distribution)
- [ ] Historical scenario playback & comparison
- [ ] Custom demand patterns (seasonal, cyclical)
- [ ] Supply chain network visualization (Sankey diagram)
- [ ] Predictive model for disruption likelihood
- [ ] Real-time data integration (ERP/MES systems)
- [ ] Export reports (PDF, Excel)

## License

[Specify your license here, e.g., MIT, Apache 2.0]

## Contact & Support

For questions or feature requests, please contact the development team or open an issue in the project repository.

---

**Built with precision. Tested with chaos. Ready for reality.**
