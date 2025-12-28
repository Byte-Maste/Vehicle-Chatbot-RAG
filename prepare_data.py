import pandas as pd
import sys

# Load your file
# Using read_excel because the file on disk is .xlsx
try:
    df = pd.read_excel('Chatbot data.xlsx')
except ImportError:
    print("Error: 'openpyxl' library is missing. Please install it using: pip install openpyxl")
    sys.exit(1)
except FileNotFoundError:
    # Fallback if the user meant a different file or it wasn't found
    try:
        df = pd.read_csv('Chatbot data.xlsx - Sheet1.csv')
    except FileNotFoundError:
        print("Error: Could not find 'Chatbot data.xlsx' or 'Chatbot data.xlsx - Sheet1.csv'")
        sys.exit(1)

# Clean headers and drop the sub-header row
# Ensure we have enough columns before assigning names
if len(df.columns) >= 7:
    df.columns = ['Problem', 'Keywords_Basic', 'Keywords_Advanced', 'Solution_Customer', 'Solution_Workshop', 'Solution_Service', 'Faced_In']
    df = df.drop(0).reset_index(drop=True)
else:
    print(f"Warning: Unexpected number of columns ({len(df.columns)}). skipping column rename.")

# Save as the cleaned file
output_file = 'Cleaned_Chatbot_Data.csv'
df.to_csv(output_file, index=False)
print(f"File '{output_file}' has been created successfully.")
