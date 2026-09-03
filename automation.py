import requests
import pandas as pd
import time
from openpyxl import Workbook
from Bio import AlignIO, Phylo

# UniProt API endpoints
UNIPROT_SEARCH_URL = "https://rest.uniprot.org/uniprotkb/search"
UNIPROT_STREAM_URL = "https://rest.uniprot.org/uniprotkb/stream"

def fetch_virus_sequences(taxonomy_id, virus_name, host_type):
    """
    Fetch all reviewed protein sequences for a given virus taxonomy ID.
    host_type: 'animal' or 'plant' for later classification.
    """
    query = f"(taxonomy_id:{taxonomy_id}) AND (reviewed:true)"
    params = {
        "query": query,
        "format": "json",
        "size": 500  # Max per page
    }
    proteins = []
    next_url = UNIPROT_SEARCH_URL
    
    while next_url:
        response = requests.get(next_url, params=params if next_url == UNIPROT_SEARCH_URL else None)
        if response.status_code != 200:
            print(f"Error fetching data for {virus_name}: {response.status_code}")
            break
        data = response.json()
        for result in data.get("results", []):
            # Extract useful fields
            acc = result.get("primaryAccession")
            seq = result.get("sequence", {}).get("value", "")
            length = result.get("sequence", {}).get("length", 0)
            # Get protein name
            protein_names = result.get("proteinDescription", {}).get("recommendedName", {})
            full_name = protein_names.get("fullName", {}).get("value", "")
            # Get function (if available)
            comments = result.get("comments", [])
            function = ""
            for comment in comments:
                if comment.get("commentType") == "FUNCTION":
                    func_text = comment.get("texts", [{}])[0].get("value", "")
                    if func_text:
                        function = func_text
                        break
            # Optional: get host information from cross-references
            # For simplicity, we assign host_type from input
            proteins.append({
                "Virus": virus_name,
                "HostType": host_type,
                "UniProtID": acc,
                "ProteinName": full_name,
                "Sequence": seq,
                "Length": length,
                "Function": function
            })
        # Pagination
        next_url = data.get("nextPageUrl")
        if next_url:
            # For subsequent requests, we don't need query params again
            params = None
            time.sleep(0.5)  # Respect API rate limits
    return proteins

def main():
    # Define dictionaries of virus taxonomy IDs and names
    # Example: you can expand these lists from ViralZone or other sources
    animal_viruses = [
        {"taxid": "11103", "name": "African swine fever virus"},
        {"taxid": "11320", "name": "Influenza A virus"},
        {"taxid": "11060", "name": "Hepatitis C virus"},
        {"taxid": "12814", "name": "SARS-CoV-2"},
        # Add more as needed
    ]
    plant_viruses = [
        {"taxid": "12234", "name": "Tobacco mosaic virus"},
        {"taxid": "12216", "name": "Potato virus Y"},
        {"taxid": "12040", "name": "Tomato spotted wilt virus"},
        # Add more as needed
    ]
    
    all_data = []
    
    for virus in animal_viruses:
        print(f"Fetching {virus['name']} (animal)")
        data = fetch_virus_sequences(virus["taxid"], virus["name"], "animal")
        all_data.extend(data)
    
    for virus in plant_viruses:
        print(f"Fetching {virus['name']} (plant)")
        data = fetch_virus_sequences(virus["taxid"], virus["name"], "plant")
        all_data.extend(data)
    
    # Convert to DataFrame
    df = pd.DataFrame(all_data)
    
    # Write to Excel with two sheets (animal and plant)
    with pd.ExcelWriter("virus_sequences.xlsx", engine="openpyxl") as writer:
        animal_df = df[df["HostType"] == "animal"]
        plant_df = df[df["HostType"] == "plant"]
        animal_df.to_excel(writer, sheet_name="Animal Viruses", index=False)
        plant_df.to_excel(writer, sheet_name="Plant Viruses", index=False)
    
    print(f"Total sequences fetched: {len(df)}")
    print("Excel file created: virus_sequences.xlsx")

if __name__ == "__main__":
    main()
    from Bio import AlignIO, Phylo