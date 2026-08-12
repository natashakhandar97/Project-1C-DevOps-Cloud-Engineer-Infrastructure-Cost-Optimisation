import csv
import sys

def analyze_cost_data(filename):
    """
    Parses the monthly cost summary to identify areas of cloud waste
    and generate FinOps optimization recommendations.
    """
    try:
        total_cost = 0
        total_budget = 0
        anomalies = []

        with open(filename, mode='r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                cost = float(row['cost'])
                budget = float(row['budget'])
                variance = float(row['variance'])
                
                total_cost += cost
                total_budget += budget
                
                # Rule: Variance > $10,000 indicates a critical anomaly/waste area
                if variance > 10000:
                    anomalies.append({
                        'month': row['month'],
                        'category': row['service_category'],
                        'variance': variance
                    })
                    
        print(f"--- LendFlow FinOps Cost Analysis ---")
        print(f"Total Cloud Spend Analysed: ${total_cost:,.2f}")
        print(f"Total Budget Allocated: ${total_budget:,.2f}")
        
        waste_percentage = ((total_cost - total_budget) / total_cost) * 100
        print(f"Overall Waste / Over-provisioning: {waste_percentage:.2f}%")
        print("\n--- Identified Critical Waste Areas (Variance > $10k) ---")
        for anomaly in anomalies:
            print(f"[{anomaly['month']}] {anomaly['category']}: ${anomaly['variance']:,.2f} over budget")
            
        print("\n--- FinOps Framework Optimization Recommendations ---")
        print("1. Compute: Deploy Compute Optimizer and Right-size EC2/RDS.")
        print("2. Storage: Enforce S3 Lifecycle policies (move to Infrequent Access).")
        print("3. Data Transfer: Implement VPC Endpoints to reduce cross-AZ/NAT costs.")
        print("4. Reservations: Commit to 1-Year Compute Savings Plans to cover 70% of baseline.")
            
    except FileNotFoundError:
        print(f"Error: {filename} not found.")
        sys.exit(1)

if __name__ == "__main__":
    analyze_cost_data("monthly_cost_summary.csv")
