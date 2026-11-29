import pandas as pd
import numpy as np

# Load dataset
input_file = r'C:\Users\shlok\Downloads\Airbnb Hotel Booking Analysis.xlsx'
df = pd.read_excel(input_file)

print(f"Raw Data Shape: {df.shape[0]} rows, {df.shape[1]} columns")

# Standardize column names
df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')

# Remove duplicate listings
df = df.drop_duplicates(subset=['id'], keep='first')

# Clean categorical columns
df['neighbourhood_group'] = df['neighbourhood_group'].astype(str).str.strip().str.title()
df['neighbourhood_group'] = df['neighbourhood_group'].replace({
    'Brookln': 'Brooklyn',
    'Manhatan': 'Manhattan',
    'Nan': np.nan
})

# Clean text columns
text_cols = [
    'name', 'host_identity_verified', 'host_name', 'neighbourhood',
    'country', 'country_code', 'cancellation_policy', 'room_type', 'house_rules'
]

for col in text_cols:
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip()
        df[col] = df[col].replace({'nan': np.nan, 'None': np.nan, '': np.nan})

# Handle invalid values and outliers
df['minimum_nights'] = df['minimum_nights'].apply(
    lambda x: abs(x) if pd.notnull(x) and x < 0 else x
)
df.loc[df['minimum_nights'] > 365, 'minimum_nights'] = np.nan

df['availability_365'] = df['availability_365'].apply(
    lambda x: np.nan if pd.notnull(x) and (x < 0 or x > 365) else x
)

# Fill missing numeric values using room type median
num_cols_impute = [
    'price', 'service_fee', 'minimum_nights', 'construction_year',
    'review_rate_number', 'calculated_host_listings_count', 'availability_365'
]

for col in num_cols_impute:
    df[col] = df.groupby('room_type')[col].transform(
        lambda x: x.fillna(x.median())
    )

# Fill missing coordinates using neighbourhood median
df['lat'] = df.groupby('neighbourhood')['lat'].transform(
    lambda x: x.fillna(x.median())
)
df['long'] = df.groupby('neighbourhood')['long'].transform(
    lambda x: x.fillna(x.median())
)

# Fill missing review values
df['reviews_per_month'] = df['reviews_per_month'].fillna(0)
df['number_of_reviews'] = df['number_of_reviews'].fillna(0)

# Fill missing categorical values
df['host_identity_verified'] = df['host_identity_verified'].fillna('unconfirmed')
df['cancellation_policy'] = df['cancellation_policy'].fillna('flexible')
df['neighbourhood_group'] = df['neighbourhood_group'].fillna('Unknown')
df['neighbourhood'] = df['neighbourhood'].fillna('Unknown')
df['country'] = df['country'].fillna('United States')
df['country_code'] = df['country_code'].fillna('US')
df['house_rules'] = df['house_rules'].fillna('No explicit rules provided.')
df['name'] = df['name'].fillna('Untitled Listing')
df['host_name'] = df['host_name'].fillna('Unknown Host')
df['instant_bookable'] = df['instant_bookable'].fillna(0).astype(int)

# Convert columns to integer type
int_cols = [
    'construction_year', 'minimum_nights', 'number_of_reviews',
    'review_rate_number', 'calculated_host_listings_count', 'availability_365'
]

for col in int_cols:
    df[col] = df[col].astype('Int64')

# Format last review date
df['last_review'] = pd.to_datetime(
    df['last_review'], errors='coerce'
).dt.strftime('%Y-%m-%d')

df['last_review'] = df['last_review'].fillna('No Reviews')

# Export cleaned dataset
output_file = r'C:\Users\shlok\Downloads\Airbnb_Cleaned_Data.xlsx'
df.to_excel(output_file, index=False, engine='openpyxl')

print("------------------------------------------")
print("Data cleaning successfully completed!")
print(f"Cleaned dataset saved to: {output_file}")
print(f"Clean Data Shape: {df.shape[0]} rows, {df.shape[1]} columns")
print(f"Total Missing Values: {df.isnull().sum().sum()}")
print("------------------------------------------")