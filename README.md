# Dialog Enterprise – Network Automation Internship Assignment

## Project Overview

This project implements the two tasks in the Dialog Enterprise Network Automation Internship Evaluation Assignment.

### Task 01 – Network Configuration Data Extraction

A Python script that reads Cisco and Huawei router configuration files, automatically detects the vendor, extracts interface details, and exports the results into an Excel spreadsheet.

**Extracted fields:**

- Main Interface
- Description
- VRF
- Vendor

**Technologies:** Python 3, Pandas, OpenPyXL

### Task 02 – ISP Network Troubleshooting AI Agent

A structured system prompt defining an ISP Network Troubleshooting AI Agent with expertise in advanced network protocols, Cisco and Huawei devices, and ISP-level troubleshooting methodologies.

The prompt is available in `task2/troubleshooting_prompt.txt`.

## Project Structure

```text
network-automation-assignment/
│
├── configs/
│   ├── router_a.txt
│   └── router_b.txt
│
├── output/
│   └── network_inventory.xlsx
│
├── src/
│   └── config_parser.py
│
├── task2/
│   └── troubleshooting_prompt.txt
│
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.11 or later
- pandas
- openpyxl

## Installation

1. Clone or download the project.
2. Open the project directory in a terminal.
3. Create and activate a virtual environment.

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

4. Install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

## How to Run

Make sure the Cisco and Huawei configuration files are available inside the `configs/` directory.

Run:

```powershell
python src/config_parser.py
```

The script processes both configuration files and generates:

```text
output/network_inventory.xlsx
```

## Vendor Detection

Vendor detection is performed programmatically using router command-line prompts and vendor-specific configuration keywords.

**Cisco indicators:**

- Cisco command-line prompt ending with `#`
- `hostname`
- `vrf definition`
- `vrf forwarding`
- `encapsulation dot1Q`

**Huawei indicators:**

- Huawei command-line prompt enclosed in angle brackets
- `sysname`
- `ip vpn-instance`
- `ip binding vpn-instance`
- `vlan-type dot1q`

If the vendor cannot be identified confidently, the script returns `Unknown`.

## Error Handling

The implementation handles:

- Missing configuration files.
- Empty configuration files.
- Unknown vendors.
- Interfaces without descriptions.
- Interfaces without VRF information.
- Malformed interface headers and incomplete VRF commands.

Valid information is extracted where possible, while missing fields are represented as empty values.

## Assumptions

1. Each router configuration is stored in a separate text file.
2. The provided sample configurations use Cisco IOS-style and Huawei VRP-style commands.
3. Each interface configuration begins with an `interface` command.
4. An exclamation mark (`!`) or a subsequent interface declaration separates interface blocks.
5. Description and VRF information are extracted from their respective interface blocks.
6. Missing optional fields are represented as empty values.
7. The script processes the two specified configuration files: `router_a.txt` and `router_b.txt`.

## Output

The generated Excel workbook contains the four required columns:

| Main Interface           | Description                  | VRF            | Vendor |
| ------------------------ | ---------------------------- | -------------- | ------ |
| GigabitEthernet0/0/0.100 | CUST_ALPHA_SERVICE_455023849 | CUSTOMER_ALPHA | Cisco  |
| GigabitEthernet0/0/0.200 | CUST_BETA_SERVICE_452397680  | CUSTOMER_BETA  | Cisco  |
| GigabitEthernet0/0/1.300 | CUST_GAMMA_SERVICE_298765432 | CUSTOMER_GAMMA | Huawei |
| GigabitEthernet0/0/1.400 | CUST_DELTA_SERVICE_099876543 | CUSTOMER_DELTA | Huawei |

## Author

Dialog Enterprise – Network Automation Internship Evaluation Assignment
