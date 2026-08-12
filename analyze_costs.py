import csv
import sys

def analyze_cost_data(filename):
    # parse the billing csv to find where we're bleeding money
    try:
        total_cost = 0
        total_budget = 0
        anomalies = []

        with open(filename, mode='r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                cost = float(row['cost'])
                budget = float(row['budget'])
                var = float(row['variance'])
                
                total_cost += cost
                total_budget += budget
                
                # if variance > 10k, it's a huge problem. flag it.
                if var > 10000:
                    anomalies.append({
                        'mth': row['month'],
                        'cat': row['service_category'],
                        'var': var
                    })
                    
        print("=== Cost Analysis Report ===")
        print(f"Total Spend: ${total_cost:,.2f}")
        print(f"Total Budget: ${total_budget:,.2f}")
        
        waste_pct = ((total_cost - total_budget) / total_cost) * 100
        print(f"Waste / Over-provisioning: {waste_pct:.2f}%")
        
        print("\n--- Big Red Flags (Variance > $10k) ---")
        for a in anomalies:
            print(f"[{a['mth']}] {a['cat']}: ${a['var']:,.2f} over budget")
            
        print("\n--- Quick Fixes ---")
        print("1. Compute: Run Compute Optimizer & shrink EC2/RDS.")
        print("2. Storage: Push old stuff to S3 IA.")
        print("3. Network: Setup VPC Endpoints (stop paying for NAT).")
        print("4. RIs: Get a 1-year Savings Plan ASAP.")
        # TODO: send this directly to a slack webhook instead of just printing
            
    except FileNotFoundError:
        print(f"Error: Couldn't find {filename}")
        sys.exit(1)

if __name__ == "__main__":
    analyze_cost_data("monthly_cost_summary.csv")
