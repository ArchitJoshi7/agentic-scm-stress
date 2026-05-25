import pandas as pd
import numpy as np
import os

class ManufacturingSimulation:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        self.machines = pd.read_csv(os.path.join(data_dir, "machines.csv"))
        self.suppliers = pd.read_csv(os.path.join(data_dir, "suppliers.csv"))
        self.inventory = pd.read_csv(os.path.join(data_dir, "inventory.csv")).set_index("item_id")
        self.baseline_demand = pd.read_csv(os.path.join(data_dir, "baseline_demand.csv"))
        
    def run(self, machine_downtime_days: int, supplier_delay_days: int, demand_spike_pct: float,
            worker_absenteeism_pct: float = 0.0, defect_rate_pct: float = 0.0, logistics_delay_days: int = 0) -> dict:
        """Run the manufacturing simulation with extended stress parameters.

        Args:
            machine_downtime_days: Days machines are completely down.
            supplier_delay_days: Additional delay added to the supplier lead time.
            demand_spike_pct: Percent increase/decrease in baseline demand.
            worker_absenteeism_pct: Reduction in effective capacity due to missing staff.
            defect_rate_pct: Percent of produced units that are defective and scrapped.
            logistics_delay_days: Days after which finished goods cannot be delivered.
        """
        # Apply demand spike
        demand_series = self.baseline_demand["demand"] * (1 + demand_spike_pct / 100.0)
        demand_series = demand_series.astype(int)

        # Base capacity (bottleneck across machines)
        base_daily_capacity = self.machines["daily_capacity"].min()
        # Adjust capacity for worker absenteeism
        effective_capacity = int(base_daily_capacity * (1 - worker_absenteeism_pct / 100.0))

        # State variables
        current_raw_metal = self.inventory.loc["Raw_Metal", "current_stock"]
        # Support both possible column names for circuit boards
        if "Circuit_Boards" in self.inventory.index:
            cb_key = "Circuit_Boards"
        else:
            cb_key = "Circuit_Board"
        current_circuit_boards = self.inventory.loc[cb_key, "current_stock"]
        current_finished_goods = self.inventory.loc["Finished_Goods", "current_stock"]

        # Supplier delay handling
        raw_metal_supplier_delay = supplier_delay_days
        raw_metal_arrival_day = self.suppliers.loc[self.suppliers["supplier_id"] == "S1", "lead_time_days"].values[0] + raw_metal_supplier_delay

        daily_logs = []
        total_production_loss = 0
        total_delayed_orders = 0
        total_defects = 0

        for day in range(1, 31):
            # Logistics delay – no fulfillment possible during delay period
            if day <= logistics_delay_days:
                # Demand is considered delayed for this day
                total_delayed_orders += demand_series.iloc[day - 1]
                possible_production = 0
                defective = 0
                fulfilled = 0
            else:
                # Supplier arrival
                if day == raw_metal_arrival_day:
                    current_raw_metal += 1000

                # Machine downtime handling
                if day <= machine_downtime_days:
                    daily_capacity = 0
                else:
                    daily_capacity = effective_capacity

                # Determine production possible given resources
                possible_production = min(daily_capacity, current_raw_metal, current_circuit_boards)

                # Apply defect rate after production
                defective = int(possible_production * defect_rate_pct / 100.0)
                total_defects += defective
                net_production = possible_production - defective

                # Update inventories: raw materials consumed for ALL units produced
                # (including defective ones which are scrapped)
                current_raw_metal -= possible_production
                current_circuit_boards -= possible_production
                current_finished_goods += net_production

                if possible_production < base_daily_capacity and day > machine_downtime_days:
                    total_production_loss += (base_daily_capacity - possible_production)

                # Fulfill demand for the day
                daily_demand = demand_series.iloc[day - 1]
                if current_finished_goods >= daily_demand:
                    fulfilled = daily_demand
                    current_finished_goods -= daily_demand
                else:
                    fulfilled = current_finished_goods
                    total_delayed_orders += (daily_demand - current_finished_goods)
                    current_finished_goods = 0

            # Record daily log
            daily_logs.append({
                "day": day,
                "demand": demand_series.iloc[day - 1],
                "produced": possible_production,
                "defective": defective,
                "fulfilled": fulfilled,
                "raw_metal_stock": current_raw_metal,
                "circuit_board_stock": current_circuit_boards,
                "finished_goods_stock": current_finished_goods
            })

        logs_df = pd.DataFrame(daily_logs)
        return {
            "summary": {
                "total_demand": int(demand_series.sum()),
                "total_produced": int(logs_df["produced"].sum()),
                "total_defective": total_defects,
                "total_delayed_orders": int(total_delayed_orders),
                "total_production_loss": int(total_production_loss),
                "final_raw_metal": int(current_raw_metal),
                "stockout_days": int((logs_df["demand"] > logs_df["fulfilled"]).sum())
            },
            "daily_logs": logs_df
        }
