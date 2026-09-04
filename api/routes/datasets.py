"""API routes for datasets information."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/datasets")
async def list_datasets():
 """List available datasets for analysis."""
 return {
 "datasets": [
 {
 "id": "cicids2017",
 "name": "CIC-IDS2017",
 "description": "Canadian Institute for Cybersecurity IDS 2017 dataset",
 "flows": 2780328,
 "attacks": ["DoS", "PortScan", "BruteForce", "WebAttack", "Infiltration"],
 },
 {
 "id": "cicids2018",
 "name": "CIC-IDS2018",
 "description": "Canadian Institute for Cybersecurity IDS 2018 dataset",
 "flows": 16232980,
 "attacks": ["DoS", "DDoS", "PortScan", "BruteForce", "WebAttack", "Infiltration", "Bot"],
 },
 {
 "id": "unsw_nb15",
 "name": "UNSW-NB15",
 "description": "UNSW-NB15 network traffic dataset",
 "flows": 257673,
 "attacks": ["Fuzzers", "Analysis", "Backdoor", "DoS", "Exploits", "Generic", "Reconnaissance", "Shellcode", "Worms"],
 },
 {
 "id": "ctu13",
 "name": "CTU-13",
 "description": "CTU-13 botnet capture dataset",
 "flows": 834088,
 "attacks": ["Botnet"],
 },
 {
 "id": "cic_iot_2023",
 "name": "CICIoT2023",
 "description": "Canadian Institute for Cybersecurity IoT 2023 dataset",
 "flows": 3300000,
 "attacks": ["DDoS", "DoS", "Reconnaissance", "Spoofing", "Mirai", "Gafgyt"],
 },
 ],
 }
