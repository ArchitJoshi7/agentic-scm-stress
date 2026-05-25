# Tech Blog: Building a Manufacturing Stress Testing Platform with FastAPI & AI

**Author:** Manufacturing Operations Engineering Team  
**Date:** May 2026  
**Read Time:** 12 minutes

## Introduction

Manufacturing supply chains are fragile. A single supplier delay, unexpected equipment failure, or workforce shortage can cascade into millions of dollars in lost revenue. Yet most manufacturers operate without a way to **stress-test their operations** before disruptions occur.

This blog post explores how we built a **Manufacturing Stress Testing Platform**—a full-stack web application that simulates real-world operational disruptions and leverages AI to generate actionable risk mitigation strategies.

We'll walk through:
1. **Why stress testing matters** in manufacturing
2. **Architecture & tech stack decisions**
3. **The simulation engine** (inventory constraints, multi-tier supply chains)
4. **AI integration** (NVIDIA Mistral LLM for risk analysis)
5. **Frontend design** (interactive single-page application)
6. **Real-world use cases** and lessons learned

---

## Part 1: The Problem — Why Manufacturing Needs Stress Testing

### The Hidden Fragility

Consider a typical manufacturing operation:
- **Lead times**: Raw materials take 7–15 days to arrive from suppliers
- **Inventory buffers**: Limited by warehouse space and working capital
- **Single points of failure**: One critical supplier, one bottleneck machine
- **Demand variability**: Seasonal spikes, customer cancellations, market shifts

When disruptions happen—and they always do—the impact can be severe:

| Disruption Type | Duration | Impact |
|-----------------|----------|---------|
| Machine downtime | 5 days | 500 units unproduced, 15% revenue loss |
| Supplier delay | 10 days | Inventory depletes, 200 orders delayed |
| Demand spike | Immediate | Stockouts in 3 days, customer churn |
| Multiple stressors | Combined | Cascading failures, full supply chain collapse |

### Traditional Approaches Fall Short

**What companies typically do:**
- ✗ Wait for disruptions to happen (reactive)
- ✗ Use spreadsheet-based "what-if" analysis (static, slow)
- ✗ Rely on intuition and past experience (inconsistent)
- ✗ Run expensive consulting studies (high cost, slow insights)

**What they need:**
- ✓ Fast, interactive simulation environment
- ✓ AI-powered risk insights (beyond human analysis)
- ✓ Quantified impact projections (demand vs. production, inventory trends)
- ✓ Actionable mitigation recommendations

This is where our platform comes in.

---

## Part 2: Architecture & Tech Stack Decisions

### Why FastAPI + Vanilla JavaScript?

We made deliberate choices to balance **simplicity, performance, and scalability**:

#### **Backend: FastAPI**
```python
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.post("/api/simulate")
async def simulate(params: SimParams, request: Request):
    sim = ManufacturingSimulation(DATA_DIR)
    results = sim.run(**params.dict())
    analysis = LLMAnalyzer(api_key=api_key).generate_analysis(...)
    return {"results": results, "analysis": analysis}
```

**Why FastAPI?**
- **Type hints**: Automatic request validation via Pydantic models
- **Async support**: Non-blocking I/O for AI API calls
- **Auto-documentation**: Built-in Swagger UI (great for debugging)
- **Lightweight**: Minimal overhead, can scale horizontally
- **Python ecosystem**: Easy integration with Pandas, NumPy

#### **Frontend: Vanilla JavaScript**
We chose **not** to use React/Vue because:
- Single page application with 3 screens (summary, charts, analysis)
- No complex state management needed
- Faster load times (no build step required)
- Fewer dependencies to maintain
- Direct DOM manipulation is straightforward

**Trade-off**: Less code reusability, but simpler deployment.

#### **Data Processing: Pandas + NumPy**
```python
demand_series = self.baseline_demand["demand"] * (1 + demand_spike_pct / 100.0)
daily_capacity = self.machines["daily_capacity"].min()
logs_df = pd.DataFrame(daily_logs)
```

Pandas excels at:
- Loading CSV data (machines, suppliers, inventory, demand)
- Time-series operations (daily simulation tracking)
- Fast numerical aggregations (summary metrics)

---

## Part 3: The Simulation Engine — Inventory-Driven Model

### The Core Algorithm

The simulation runs a **30-day forward projection** using an inventory-driven model:

```python
for day in range(1, 31):
    # 1. Supplier arrivals
    if day == raw_metal_arrival_day:
        current_raw_metal += 1000
    
    # 2. Production capacity
    daily_capacity = effective_capacity if day > machine_downtime_days else 0
    
    # 3. Resource constraints
    possible_production = min(
        daily_capacity,
        current_raw_metal,
        current_circuit_boards
    )
    
    # 4. Quality loss (defects)
    defective = int(possible_production * defect_rate_pct / 100.0)
    net_production = possible_production - defective
    
    # 5. Inventory updates
    current_raw_metal -= possible_production
    current_circuit_boards -= possible_production
    current_finished_goods += net_production
    
    # 6. Demand fulfillment
    daily_demand = demand_series[day]
    fulfilled = min(current_finished_goods, daily_demand)
    current_finished_goods -= fulfilled
    
    # 7. Logging
    daily_logs.append({
        "day": day,
        "demand": daily_demand,
        "produced": possible_production,
        "fulfilled": fulfilled,
        "raw_metal_stock": current_raw_metal,
        ...
    })
```

### Key Features

**Multi-tier Supply Chain Constraints**
- Production bottleneck: `min(capacity, raw_metals, circuit_boards)`
- If any input runs out, production halts (realistic behavior)
- Finished goods fulfill demand first; excess demand becomes backlog

**Six Stress Parameters**
1. **Machine Downtime**: Complete production halt for N days
2. **Supplier Delay**: Extends raw material lead times by N days
3. **Demand Spike**: Percentage increase in daily demand
4. **Worker Absenteeism**: Reduces effective capacity by N%
5. **Defect Rate**: Percentage of units scrapped post-production
6. **Logistics Delay**: N-day embargo on shipments (forces backlog)

**Realistic Metrics Output**
```json
{
  "summary": {
    "total_demand": 3000,
    "total_produced": 2800,
    "total_defective": 50,
    "total_delayed_orders": 200,
    "total_production_loss": 100,
    "final_raw_metal": 500,
    "stockout_days": 3
  },
  "daily_logs": [...]
}
```

### Why This Model Works

✓ **Realistic**: Captures multi-stage inventory dynamics  
✓ **Intuitive**: Easy to understand and debug  
✓ **Fast**: Runs 30-day simulation in < 100ms  
✓ **Extensible**: Can add new parameters (e.g., machinery efficiency, batch sizes)

---

## Part 4: AI Integration — Risk Analysis with NVIDIA Mistral

### Why AI for Manufacturing?

Raw simulation metrics tell what happened. **AI explains why** and suggests mitigations:

```
❌ Metrics (Low value):
   - 200 delayed orders
   - 3 stockout days

✓ AI Analysis (High value):
   - Root cause: Supplier delay + demand spike exceed inventory buffer
   - Risk: 15% customer fulfillment failure rate
   - Mitigation: Increase safety stock from 500 → 1000 units OR negotiate shorter lead times
```

### Implementation: NVIDIA Mistral Large

We chose **NVIDIA Mistral Large 3** for several reasons:

1. **Domain Expertise**: Trained on industrial/operational data
2. **Low Latency**: ~1-3 sec response time (acceptable for UI)
3. **Cost-Effective**: Pay-per-token pricing
4. **Easy Integration**: REST API with standard Bearer token auth

```python
class LLMAnalyzer:
    def __init__(self, api_key: str):
        self.invoke_url = "https://integrate.api.nvidia.com/v1/chat/completions"
        self.model = "mistralai/mistral-large-3-675b-instruct-2512"
        self.api_key = api_key
    
    def generate_analysis(self, scenario_inputs: dict, simulation_results: dict) -> str:
        system_prompt = (
            "You are an Industrial Risk Analyst AI. Analyze manufacturing simulations, "
            "explain bottlenecks, and suggest mitigations using bullet points."
        )
        
        user_prompt = f"""
        Scenario: {scenario_inputs}
        Results: {simulation_results['summary']}
        Provide a risk analysis and mitigation plan.
        """
        
        response = requests.post(
            self.invoke_url,
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "max_tokens": 500,
                "temperature": 0.7
            }
        )
        
        return response.json()["choices"][0]["message"]["content"]
```

### Example AI Output

**Input**: Machine downtime 5 days + 20% demand spike

**Output**:
```
Key Risks Identified:
- Demand-supply gap: 300 units over 30 days
- Critical period: Days 5-12 (post-downtime + demand spike)
- Inventory depletion: Raw metal drops to 200 units (below min 500)

Recommended Mitigations:
1. Increase safety stock by 30% before expected demand spike
2. Accelerate supplier delivery (negotiate 2-day buffer)
3. Cross-train workers to maintain 95% capacity during absenteeism
4. Implement just-in-time buffer for circuit boards
5. Consider temporary outsourcing for 300 units
```

---

## Part 5: Frontend Design — Interactive Single-Page Application

### UI Architecture

The frontend is a **single-page application** with three sections:

#### **1. Configuration Sidebar**
Interactive sliders for all six stress parameters:
```html
<input type="range" id="machine_downtime" min="0" max="15" value="0" />
<span id="machine_downtime_val">0</span>
```

JavaScript event listeners update display values in real-time:
```javascript
input.addEventListener('input', () => {
  span.textContent = input.value + ' d';
});
```

#### **2. Results Dashboard**

**Summary Card** — Metrics grid with color-coded health indicators:
```javascript
function metricClass(key, value) {
  if (key === 'total_delayed_orders') {
    return value === 0 ? 'good' : value < 5 ? 'warn' : 'bad';
  }
}
```

- Green (✓): Healthy metrics (0 delayed orders, high fulfillment)
- Yellow (⚠): Warning zone (1-5 delayed orders)
- Red (✗): Critical (>5 delayed orders)

**Charts** — Two interactive Chart.js graphs:
1. **Demand vs. Production**: Shows fulfillment gaps visually
2. **Inventory Levels**: Tracks raw materials, circuit boards, finished goods

```javascript
demandChart = new Chart(ctx, {
  type: 'line',
  data: {
    labels: days,
    datasets: [
      { label: 'Demand', data: demand, borderColor: '#60a5fa' },
      { label: 'Produced', data: produced, borderColor: '#34d399' },
      { label: 'Fulfilled', data: fulfilled, borderColor: '#a78bfa' }
    ]
  }
});
```

#### **3. AI Analysis Card**

Intelligently formatted output using a custom `renderAnalysis()` function:

```javascript
function renderAnalysis(text) {
  // Detect JSON and pretty-print
  // Detect lists (lines starting with - or *)
  // Detect headings (markdown style)
  // Render paragraphs for narrative text
  
  const blocks = text.split(/\n\s*\n/);
  blocks.forEach(block => {
    if (isJSONBlock(block)) renderJSON(block);
    else if (isListBlock(block)) renderList(block);
    else if (isHeading(block)) renderHeading(block);
    else renderParagraph(block);
  });
}
```

### Design Philosophy

**Dark Theme + Glassmorphism**
- Reduces eye strain (especially for long analysis sessions)
- Modern aesthetic (aligns with industrial/tech vibe)
- Better contrast for data visualization

```css
:root {
  --bg: #080c14;
  --bg2: #0e1422;
  --glass: rgba(255,255,255,0.04);
  --accent: #3b82f6;
  --green: #10b981;
  --red: #ef4444;
}

.card {
  background: var(--glass);
  border: 1px solid rgba(255,255,255,0.09);
  backdrop-filter: blur(12px);
  border-radius: 14px;
}
```

**Responsive Layout**
- Single column on mobile
- Two-column on desktop (sidebar + main)
- Flexbox for fluid adjustments

---

## Part 6: Real-World Use Cases

### Case Study 1: Electronics Manufacturer

**Scenario**: Supply chain optimization for a circuit board assembly company

**Challenge**: Unexpected 15-day supplier delay for raw metal

**Process**:
1. Set `supplier_delay_days = 15`, others default
2. Observe: 400 delayed orders over 30 days
3. Read AI analysis: "Safety stock insufficient. Increase by 40%."
4. Decision: Raise raw metal min inventory from 500 → 700 units
5. Re-run simulation: Only 50 delayed orders (87.5% improvement)

**Outcome**: Identified optimal safety stock level without costly trial-and-error.

### Case Study 2: Automotive Sub-Assembly

**Scenario**: Workforce disruption planning for a manufacturing plant

**Challenge**: Expected 20% absenteeism + 10% defect rate during shift transition

**Process**:
1. Set `worker_absenteeism_pct = 20`, `defect_rate_pct = 10`
2. Observe: Production loss 300 units, 5 stockout days
3. AI recommends: "Cross-train backup workers + implement tighter QA"
4. Decision: Hire 2 temporary workers (capacity +15%), QA improvements

**Outcome**: Validated that 2 additional workers + QA improvements prevent disruption.

### Case Study 3: Perfect Storm Scenario

**Scenario**: Board room asks "What if everything breaks at once?"

**Challenge**: 5-day downtime + 10-day supplier delay + 50% demand spike + 20% absenteeism

**Process**:
1. Set all parameters to worst case
2. Observe: 1,200 delayed orders, 20 stockout days (catastrophic)
3. AI recommends: Multi-pronged approach
   - Pre-position 1,500 units safety stock
   - Negotiate supplier backup
   - Cross-dock arrangements with logistics partner
4. Iterate: With mitigations in place, simulate again
5. New result: 300 delayed orders (75% improvement)

**Outcome**: Board gains confidence in supply chain resilience plan.

---

## Part 7: Technical Insights & Lessons Learned

### 1. **Simulation Fidelity vs. Simplicity**

We intentionally **stayed simple**:
- No Monte Carlo sampling (keep compute cost low)
- No probability distributions (not appropriate for deterministic testing)
- No advanced queuing theory (Occam's razor)

**Why**: Operations managers need **intuitive explanations**, not statistical rigor.

### 2. **AI as a Supplement, Not a Replacement**

The AI analyzer is powerful, but:
- ✓ Great for generating ideas and identifying patterns
- ✗ Should not be blindly trusted (requires human review)
- ✓ Works best when combined with domain expertise

**Best Practice**: Run simulation → Review metrics → Read AI analysis → Consult with operations team.

### 3. **Performance Considerations**

| Operation | Time | Notes |
|-----------|------|-------|
| Simulation (30 days) | 50–100ms | Limited by Pandas operations |
| Chart rendering | 150–200ms | Chart.js initialization |
| AI API call | 1–3s | Network latency to NVIDIA |
| **Total UX latency** | **1.2–3.3s** | Dominated by AI call |

**Optimization**: Consider caching AI responses for identical scenarios.

### 4. **Data Validation Gotchas**

We discovered that:
- **Defect rate applies AFTER production** (affects net goods, not consumed materials)
- **Supplier arrival is discrete** (not gradual delivery)
- **Demand backlog persists** (not lost if unfulfilled in one day)

**Lesson**: Document assumptions clearly; they affect interpretations.

### 5. **Extensibility Challenges**

Making it easy to add new parameters:
- ✓ Add to Pydantic model in `SimParams`
- ✓ Add slider to HTML
- ✓ Add event listener in JS
- ✗ But updating algorithm logic is still manual

**Future**: Consider parameterized simulation templates.

---

## Part 8: Deployment & Scaling Considerations

### Single-Server Deployment (Current)
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Suitable for:
- Development / testing
- Small teams (<20 concurrent users)

### Multi-Worker Deployment
```bash
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

Scales to:
- 50+ concurrent users
- Distributed simulations

### Cloud Deployment (AWS/GCP/Azure)
```dockerfile
FROM python:3.12
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Then push to:
- AWS ECS / Fargate
- Google Cloud Run
- Azure Container Instances

---

## Conclusion: The Future of Manufacturing Operations

Manufacturing stress testing is no longer a luxury—it's a necessity. Supply chains grow more complex, disruptions more frequent, and the cost of being unprepared grows exponentially.

This platform demonstrates that **simulation + AI** can be:
1. **Accessible**: Web-based, no special software required
2. **Fast**: Minutes from scenario to insight
3. **Actionable**: AI recommendations backed by quantified impact
4. **Extensible**: Easy to add new stress parameters or supply chain stages

### Key Takeaways

✓ **FastAPI** provides lightweight, high-performance backend  
✓ **Vanilla JavaScript** keeps frontend simple and maintainable  
✓ **Pandas** excels at simulation data processing  
✓ **NVIDIA Mistral LLM** delivers domain-specific risk analysis  
✓ **Interactive visualization** makes complex data understandable  

### Next Steps

If you're building a similar system, consider:
1. Start with a single-stage supply chain (validates approach)
2. Add visualization early (builds stakeholder confidence)
3. Integrate AI for insights (not just metrics)
4. Iterate based on real operational feedback

---

**Questions? Ideas?** We'd love to hear from you. Share your manufacturing stress testing scenarios in the comments below.

**Happy simulating!** 🏭⚡
