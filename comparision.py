import pandas as pd
import tkinter as tk
from tkinter import filedialog
import os
import numpy as np
import matplotlib.pyplot as plt

def select_file(dialog_title):
    """Opens a graphical file dialog with a custom title."""
    root = tk.Tk()
    root.withdraw() 
    root.attributes('-topmost', True)

    file_path = filedialog.askopenfilename(
        title=dialog_title,
        filetypes=[
            ("Data Files", "*.xlsx *.xls *.csv"), 
            ("Excel Files", "*.xlsx *.xls"),
            ("CSV Files", "*.csv")
        ]
    )
    return file_path

def load_data(file_path):
    """Helper function to load either CSV or Excel."""
    _, file_extension = os.path.splitext(file_path)
    if file_extension.lower() == '.csv':
        return pd.read_csv(file_path)
    elif file_extension.lower() in ['.xlsx', '.xls']:
        return pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format.")

def process_charger_data(df):
    """Processes charger session data (Summation)."""
    df['Energy Delivered (kWh)'] = pd.to_numeric(df['Energy Delivered (kWh)'], errors='coerce').fillna(0)
    df['Start Time'] = pd.to_datetime(df['Start Time'])
    df['Date'] = df['Start Time'].dt.date
    
    daily_charger = df.groupby('Date')['Energy Delivered (kWh)'].sum().reset_index()
    daily_charger.columns = ['Date', 'Dispensed Energy (Charger kWh)']
    return daily_charger

def process_meter_data(df):
    """Processes NEA ToD meter data (Cumulative Max - Min)."""
    energy_col = 'Active Energy Import (+A)(kWh)'
    time_col = 'Data Time'
    
    df[energy_col] = pd.to_numeric(df[energy_col], errors='coerce').fillna(0)
    df[time_col] = pd.to_datetime(df[time_col])
    df['Date'] = df[time_col].dt.date
    
    daily_meter = df.groupby('Date')[energy_col].agg(
        lambda x: x.max() - x.min()
    ).reset_index()
    
    daily_meter.columns = ['Date', 'Grid Energy (NEA Meter kWh)']
    return daily_meter

def plot_reconciliation(df, output_dir):
    """Generates a dual-axis chart for energy and efficiency."""
    # Ensure dates are sorted for the X-axis
    df = df.sort_values('Date')
    dates = df['Date'].astype(str)
    
    # Create the figure and the primary axis (for kWh)
    fig, ax1 = plt.subplots(figsize=(12, 6))
    
    x = np.arange(len(dates))
    width = 0.35  
    
    # Plotting the grouped bars
    bars1 = ax1.bar(x - width/2, df['Grid Energy (NEA Meter kWh)'], width, label='Grid (NEA Meter)', color='#1f77b4')
    bars2 = ax1.bar(x + width/2, df['Dispensed Energy (Charger kWh)'], width, label='Dispensed (Charger)', color='#ff7f0e')
    
    ax1.set_xlabel('Date', fontweight='bold')
    ax1.set_ylabel('Energy (kWh)', fontweight='bold')
    ax1.set_title('Daily EV Site Energy Reconciliation & Efficiency', fontsize=14, fontweight='bold', pad=15)
    ax1.set_xticks(x)
    ax1.set_xticklabels(dates, rotation=45, ha='right')
    ax1.grid(axis='y', linestyle='--', alpha=0.7)
    
    # Create the secondary axis (for Efficiency %)
    ax2 = ax1.twinx()
    line1 = ax2.plot(x, df['Site Efficiency (%)'], color='#2ca02c', marker='o', linestyle='-', linewidth=2, label='Site Efficiency (%)')
    
    ax2.set_ylabel('Efficiency (%)', color='#2ca02c', fontweight='bold')
    ax2.tick_params(axis='y', labelcolor='#2ca02c')
    
    # Dynamically set Y-axis limits for efficiency to give the line room to breathe
    max_eff = df['Site Efficiency (%)'].max()
    ax2.set_ylim(0, max([110, max_eff + 10])) 
    
    # Combine legends from both axes
    lines_labels = [ax.get_legend_handles_labels() for ax in [ax1, ax2]]
    lines, labels = [sum(lol, []) for lol in zip(*lines_labels)]
    ax1.legend(lines, labels, loc='upper left', bbox_to_anchor=(1.05, 1))
    
    plt.tight_layout()
    
    # Save the plot as an image
    plot_filename = os.path.join(output_dir, "Reconciliation_Chart.png")
    plt.savefig(plot_filename, dpi=300, bbox_inches='tight')
    print(f"✅ Chart successfully saved to: {plot_filename}")
    
    # Display the plot
    plt.show()

def generate_comparison_report():
    print("--- Starting EV Site Energy Reconciliation ---")
    
    charger_file = select_file("Step 1/2: Select Charger Data (Session Sums)")
    if not charger_file:
        print("Cancelled at Step 1.")
        return

    meter_file = select_file("Step 2/2: Select NEA ToD Meter Data (Cumulative)")
    if not meter_file:
        print("Cancelled at Step 2.")
        return

    try:
        df_charger_raw = load_data(charger_file)
        df_meter_raw = load_data(meter_file)

        charger_summary = process_charger_data(df_charger_raw)
        meter_summary = process_meter_data(df_meter_raw)

        comparison_df = pd.merge(meter_summary, charger_summary, on='Date', how='outer').fillna(0)

        comparison_df['System Loss (kWh)'] = comparison_df['Grid Energy (NEA Meter kWh)'] - comparison_df['Dispensed Energy (Charger kWh)']
        
        comparison_df['Site Efficiency (%)'] = np.where(
            comparison_df['Grid Energy (NEA Meter kWh)'] > 0,
            (comparison_df['Dispensed Energy (Charger kWh)'] / comparison_df['Grid Energy (NEA Meter kWh)']) * 100,
            0
        )
        
        comparison_df['Site Efficiency (%)'] = comparison_df['Site Efficiency (%)'].round(2)
        comparison_df['System Loss (kWh)'] = comparison_df['System Loss (kWh)'].round(2)

        print("\n--- Daily Energy Reconciliation Summary ---")
        print(comparison_df.to_string(index=False))
        
        input_dir = os.path.dirname(charger_file)
        output_filename = os.path.join(input_dir, "NEA_vs_Charger_Reconciliation.xlsx")
        
        comparison_df.to_excel(output_filename, index=False)
        print(f"\n✅ Success! Reconciliation report saved to: {output_filename}")
        
        # Call the new plotting function
        plot_reconciliation(comparison_df, input_dir)

    except Exception as e:
        print(f"\n❌ An error occurred during processing: {e}")

if __name__ == "__main__":
    generate_comparison_report()