import pandas as pd
import tkinter as tk
from tkinter import filedialog
import os

def get_file_path():
    """
    Opens a graphical file dialog to select an Excel or CSV file.
    """
    root = tk.Tk()
    root.withdraw() 
    root.attributes('-topmost', True)

    # Added .csv to the allowed file types
    file_path = filedialog.askopenfilename(
        title="Select Charging Data File",
        filetypes=[
            ("Data Files", "*.xlsx *.xls *.csv"), 
            ("Excel Files", "*.xlsx *.xls"),
            ("CSV Files", "*.csv"),
            ("All Files", "*.*")
        ]
    )
    
    return file_path

def calculate_daily_energy():
    """
    Prompts user for a data file containing charging data and calculates 
    the total energy delivered per day.
    """
    print("Waiting for file selection...")
    file_path = get_file_path()

    if not file_path:
        print("Operation cancelled. No file was selected.")
        return

    try:
        print(f"Loading data from: {file_path}")
        
        # 1. Determine file extension
        file_name, file_extension = os.path.splitext(file_path)
        
        # 2. Read the file based on its extension using pandas
        if file_extension.lower() == '.csv':
            df = pd.read_csv(file_path)
        elif file_extension.lower() in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path)
        else:
            print(f"Error: Unsupported file format '{file_extension}'. Please select a CSV or Excel file.")
            return

        # 3. Ensure 'Energy Delivered (kWh)' is numeric
        df['Energy Delivered (kWh)'] = pd.to_numeric(df['Energy Delivered (kWh)'], errors='coerce').fillna(0)

        # 4. Convert 'Start Time' to a datetime object
        df['Start Time'] = pd.to_datetime(df['Start Time'])

        # 5. Extract the Date into a new column
        df['Date'] = df['Start Time'].dt.date

        # 6. Group by 'Date' and sum the energy
        daily_consumption = df.groupby('Date')['Energy Delivered (kWh)'].sum().reset_index()

        # 7. Rename columns for output
        daily_consumption.columns = ['Date', 'Total Energy Delivered (kWh)']

        # Print the results
        print("\n--- Daily Energy Consumption ---")
        print(daily_consumption.to_string(index=False))
        
        # 8. Save the result matching the input file format
        input_dir = os.path.dirname(file_path)
        
        if file_extension.lower() == '.csv':
            output_filename = os.path.join(input_dir, "daily_energy_summary_ocpp.csv")
            daily_consumption.to_csv(output_filename, index=False)
        else:
            output_filename = os.path.join(input_dir, "daily_energy_summary_ocpp.xlsx")
            daily_consumption.to_excel(output_filename, index=False)
            
        print(f"\nSummary successfully saved to: {output_filename}")

    except Exception as e:
        print(f"An error occurred while processing the file: {e}")

# --- Run the program ---
if __name__ == "__main__":
    calculate_daily_energy()