# viral-mimicry
This script, 

1. Takes a list of viruses (with their taxonomy IDs).
2. Connects to the UniProt API to fetch protein data.
3. Retrieves:
   - Protein ID
   - Protein name
   - Amino acid sequence
   - Sequence length
   - Known biological function
4. Saves everything into one Excel file with two separate sheets:
   - `Animal Viruses`
   - `Plant Viruses`
