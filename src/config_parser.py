
import re
from pathlib import Path
import pandas as pd


# 1. PROJECT PATHS
PROJECT_DIR = Path(__file__).resolve().parent.parent

CONFIG_DIR = PROJECT_DIR / "configs"
OUTPUT_DIR = PROJECT_DIR / "output"

OUTPUT_FILE = OUTPUT_DIR / "network_inventory.xlsx"


# 2. VENDOR DETECTION
def detect_vendor(config_text):
    """
    Detect the router vendor using CLI prompts
    and vendor-specific configuration keywords.
    """

    text = config_text.lower()

    # Cisco indicators
    cisco_prompt = re.search(r"^\s*[\w.-]+#",text,re.MULTILINE)

    cisco_keywords = ["hostname ","vrf definition ","vrf forwarding ","encapsulation dot1q "]

    # Huawei indicators
    huawei_prompt = re.search(r"^\s*<[^>\r\n]+>",text,re.MULTILINE)

    huawei_keywords = ["sysname ","ip vpn-instance ","ip binding vpn-instance ","vlan-type dot1q "]

    # Calculate vendor scores
    cisco_score = sum(keyword in text for keyword in cisco_keywords)

    huawei_score = sum(keyword in text for keyword in huawei_keywords)

    # Give additional weight to commandline prompts
    if cisco_prompt:
        cisco_score += 3

    if huawei_prompt:
        huawei_score += 3

    # Determine vendor
    if cisco_score > huawei_score:
        return "Cisco"

    elif huawei_score > cisco_score:
        return "Huawei"

    return "Unknown"

# 3. EXTRACT INTERFACE BLOCKS
def extract_interface_blocks(config_text):

    """
    Extract each interface and its configuration lines.
    """

    blocks = []
    current_block = []

    for line in config_text.splitlines():
        line = line.strip()

        # Start of a new interface
        if re.match(r"^interface\s+\S+", line, re.IGNORECASE):

            # Save previous interface block
            if current_block:
                blocks.append(current_block)

            current_block = [line]

        # End of an interface block
        elif line == "!":

            if current_block:
                blocks.append(current_block)
                current_block = []

        # Add lines belonging to the current interface
        elif current_block:
            current_block.append(line)

    # Save the final block if the file doest end with !
    if current_block:
        blocks.append(current_block)

    return blocks

# 4. PARSE INTERFACE DETAILS
def parse_interface(block, vendor):

    """
    Extract interface name, description and VRF.
    """

    block_text = "\n".join(block)

    # Extract interface name
    interface_match = re.search(r"^interface\s+(\S+)",block[0],re.IGNORECASE)

    if not interface_match:
        return None

    interface_name = interface_match.group(1)

    # Extract description
    description_match = re.search( r"^\s*description\s+(.+)$",block_text,re.MULTILINE | re.IGNORECASE)

    description = (
        description_match.group(1).strip()
        if description_match
        else ""
    )

    # Extract VRF based on vendor
    if vendor == "Cisco":
        vrf_pattern = r"^\s*vrf forwarding\s+(\S+)"

    elif vendor == "Huawei":
        vrf_pattern = r"^\s*ip binding vpn-instance\s+(\S+)"

    else:

        vrf_pattern = (
            r"^\s*(?:vrf forwarding|"
            r"ip binding vpn-instance)\s+(\S+)"
        )

    vrf_match = re.search(vrf_pattern,block_text,re.MULTILINE | re.IGNORECASE )

    vrf = vrf_match.group(1) if vrf_match else ""

    return {"Main Interface": interface_name,"Description": description,"VRF": vrf,"Vendor": vendor}


# 5. PROCESS CONFIGURATION FILE
def process_config_file(file_path):

    """
    Read one configuration file and extract its records.
    """

    print(f"\nProcessing: {file_path.name}")

    try:

        config_text = file_path.read_text(encoding="utf-8-sig")

    except (OSError, UnicodeError) as error:

        print(f"Could not read {file_path.name}: {error}")
        return []

    if not config_text.strip():

        print(f"Warning: {file_path.name} is empty.")
        return []

    # Detect vendor
    vendor = detect_vendor(config_text)

    if vendor == "Unknown":

        print(f"Warning: Could not identify vendor in {file_path.name}.")

    print(f"Detected vendor: {vendor}")

    # Extract interface blocks
    interface_blocks = extract_interface_blocks(config_text)

    records = []

    for block in interface_blocks:

        record = parse_interface(block, vendor)

        if record:
            records.append(record)

    print(f"Interfaces extracted: {len(records)}")

    return records

# 6. MAIN FUNCTION
def main():

    all_records = []

    config_files = [CONFIG_DIR / "router_a.txt",CONFIG_DIR / "router_b.txt"]

    for file_path in config_files:

        if not file_path.is_file():

            print(f"Warning: File not found: {file_path}")
            continue

        records = process_config_file(file_path)

        all_records.extend(records)

    # Excel columns
    columns = ["Main Interface","Description","VRF","Vendor"]

    # Create DataFrame
    df = pd.DataFrame(all_records, columns=columns)

    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Generate Excel file
    df.to_excel(OUTPUT_FILE, index=False)

    print("\n===================================")
    print("NETWORK CONFIGURATION EXTRACTION")
    print("===================================")

    print(df.to_string(index=False))

    print(f"\nExcel file generated: {OUTPUT_FILE}")


# 7. PROGRAM ENTRY POINT
if __name__ == "__main__":
    main()