import numpy as np
import math
import matplotlib.pyplot as plt

def monte_carlo_call_price(S, K, T, r, sigma, n_simulations=10000):
    """
    Calculates the price of a European Call Option using Monte Carlo Simulation.
    Includes simplified explanations for a 5-year-old.
    """
    
    # 1. The Magic Coin (Randomness)
    # Story: We roll a million magical dice to decide what happens in every imaginary world.
    # Math: Generate standard normal random variables.
    Z = np.random.standard_normal(n_simulations)
    
    # 2. Fast Forward Time (Geometric Brownian Motion)
    # Story: We zoom into the future! In some worlds, the car costs $150! In others, only $80.
    # Math: S_T = S * exp((r - 0.5 * sigma^2) * T + sigma * sqrt(T) * Z)
    S_T = S * np.exp((r - 0.5 * sigma**2) * T + sigma * np.sqrt(T) * Z)
    
    # 3. Check for Winners (Payoff)
    # Story: We check how much money we saved in each world. Sometimes we save a lot, sometimes nothing.
    # Math: Payoff = max(S_T - K, 0)
    payoffs = np.maximum(S_T - K, 0)
    
    # 4. The Average (Expected Value)
    # Story: We put all the savings in a big piggy bank and see what the average prize is.
    # Math: Average Payoff = mean(payoffs)
    average_payoff = np.mean(payoffs)
    
    # 5. Time Travel Back (Discounting)
    # Story: A chocolate bar tomorrow is nice, but one TODAY is better! We adjust the price to pay today.
    # Math: Price = exp(-r * T) * Average Payoff
    price = np.exp(-r * T) * average_payoff
    
    return price, S_T  # Returning S_T for visualization

def visualize_simulation(S, K, T, r, sigma, n_simulations, n_paths=100):
    """
    Visualizes the Monte Carlo simulation paths and the final distribution.
    """
    dt = T / 252 # Daily steps for visualization smoothness (approx 1 year trading days)
    steps = int(T / dt)
    
    # Generate paths for visualization (only a few, not all millions)
    # We allow the user to specify n_paths to avoid cluttering the chart
    time_grid = np.linspace(0, T, steps + 1)
    paths = np.zeros((steps + 1, n_paths))
    paths[0] = S
    
    for t in range(1, steps + 1):
        z = np.random.standard_normal(n_paths)
        # Detailed GBM path simulation step-by-step
        paths[t] = paths[t-1] * np.exp((r - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * z)
        
    plt.figure(figsize=(14, 6))

    # Plot 1: Simulation Paths
    plt.subplot(1, 2, 1)
    plt.plot(time_grid, paths, lw=1, alpha=0.6)
    plt.axhline(K, color='r', linestyle='--', label=f'Strike Price ({K})')
    plt.title(f'Monte Carlo Simulation: {n_paths} Possible Futures')
    plt.xlabel('Time (Years)')
    plt.ylabel('Stock Price')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Plot 2: Final Distribution
    # We re-run the full simulation endpoint generation here to get the full histogram
    price_estimate, S_T_all = monte_carlo_call_price(S, K, T, r, sigma, n_simulations)
    
    plt.subplot(1, 2, 2)
    plt.hist(S_T_all, bins=50, color='skyblue', edgecolor='black', alpha=0.7)
    plt.axvline(K, color='r', linestyle='--', linewidth=2, label=f'Strike Price ({K})')
    plt.axvline(np.mean(S_T_all), color='g', linestyle='-.', linewidth=2, label=f'Mean Price ({np.mean(S_T_all):.2f})')
    plt.title(f'Distribution of Final Prices (Simulations: {n_simulations})')
    plt.xlabel('Final Stock Price')
    plt.ylabel('Frequency')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('monte_carlo_viz.png') # Save to file for user to check
    print("Visualization saved as 'monte_carlo_viz.png'")
    # plt.show() # Uncomment if running locally to see the popup

# --- Example Usage ---
if __name__ == "__main__":
    # Input parameters
    stock_price = 100.0
    strike_price = 100.0
    time_to_maturity = 1.0
    risk_free_rate = 0.05
    volatility = 0.2
    simulations = 100000 

    print(f"Running Monte Carlo Simulation...")
    estimated_price, _ = monte_carlo_call_price(stock_price, strike_price, time_to_maturity, risk_free_rate, volatility, simulations)

    # Black-Scholes check
    def norm_cdf(x):
        return (1.0 + math.erf(x / math.sqrt(2.0))) / 2.0

    d1 = (math.log(stock_price / strike_price) + (risk_free_rate + 0.5 * volatility ** 2) * time_to_maturity) / (volatility * math.sqrt(time_to_maturity))
    d2 = d1 - volatility * math.sqrt(time_to_maturity)
    bs_price = stock_price * norm_cdf(d1) - strike_price * math.exp(-risk_free_rate * time_to_maturity) * norm_cdf(d2)

    print(f"Monte Carlo Estimated Price: {estimated_price:.4f}")
    print(f"Black-Scholes Exact Price:   {bs_price:.4f}")
    
    # Visualization
    print("Generating Visualization...")
    visualize_simulation(stock_price, strike_price, time_to_maturity, risk_free_rate, volatility, simulations, n_paths=50)
