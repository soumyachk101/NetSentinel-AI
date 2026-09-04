"""NetSentinel AI - API client for backend communication."""

import json
import time
from typing import Any

import requests

from dashboard.config import API_BASE_URL, ANALYSIS_TIMEOUT_SECONDS


class NetSentinelAPI:
	"""Client for communicating with the NetSentinel AI FastAPI backend."""
	
	def __init__(self, base_url: str = API_BASE_URL, demo_mode: bool = True):
		self.base_url = base_url
		self.demo_mode = demo_mode
		self._session_id = None
		self._results_cache = {}
		self._demo_data = None
	
	def _url(self, path: str) -> str:
		return f"{self.base_url}{path}"
	
	def health_check(self) -> bool:
		"""Check if the backend is healthy."""
		if self.demo_mode:
			return True
		try:
			resp = requests.get(self._url("/health"), timeout=5)
			return resp.status_code == 200
		except Exception:
			return False
	
	def upload_file(self, file) -> str:
		"""Upload a PCAP/CSV file for analysis."""
		if self.demo_mode:
			self._session_id = f"demo_{int(time.time())}"
			self._demo_data = None
			return self._session_id
		try:
			files = {"file": (file.name, file, "application/octet-stream")}
			resp = requests.post(self._url("/api/v1/analyze"), files=files, timeout=30)
			resp.raise_for_status()
			data = resp.json()
			session_id = data.get("session_id")
			if session_id:
				self._session_id = session_id
				return session_id
			return None
		except requests.exceptions.Timeout:
			raise Exception("Upload timed out. Please try again.")
		except requests.exceptions.ConnectionError:
			raise Exception("Cannot connect to the analysis server.")
		except requests.exceptions.HTTPError as e:
			raise Exception(f"Server error: {e}")
		except Exception as e:
			raise Exception(f"Upload failed: {str(e)}")
	
	def get_status(self, session_id: str) -> dict:
		if self.demo_mode:
			return {"status": "completed", "progress": 100, "message": "Analysis complete"}
		try:
			resp = requests.get(self._url(f"/api/v1/status/{session_id}"), timeout=10)
			resp.raise_for_status()
			return resp.json()
		except Exception:
			return {"status": "error", "progress": 0, "message": "Failed to fetch status"}
	
	def get_results(self, session_id: str):
		if session_id in self._results_cache:
			return self._results_cache[session_id]
		if self.demo_mode:
			from dashboard.utils.helpers import generate_full_mock_results
			self._demo_data = generate_full_mock_results()
			self._results_cache[session_id] = self._demo_data
			return self._demo_data
		try:
			resp = requests.get(self._url(f"/api/v1/results/{session_id}"), timeout=ANALYSIS_TIMEOUT_SECONDS)
			resp.raise_for_status()
			data = resp.json()
			self._results_cache[session_id] = data
			return data
		except requests.exceptions.Timeout:
			raise Exception("Analysis timed out.")
		except requests.exceptions.ConnectionError:
			raise Exception("Cannot connect to the server.")
		except Exception as e:
			raise Exception(f"Failed to fetch results: {str(e)}")
	
	def get_datasets(self) -> list:
		if self.demo_mode:
			return [{"id": "demo_1", "name": "Demo: Normal Traffic", "flows": 12450, "date": "2025-01-15"}, {"id": "demo_2", "name": "Demo: Suspicious Activity", "flows": 8320, "date": "2025-02-20"}, {"id": "demo_3", "name": "Demo: Multi-Stage Attack", "flows": 45100, "date": "2025-03-10"}]
		try:
			resp = requests.get(self._url("/api/v1/datasets"), timeout=10)
			resp.raise_for_status()
			return resp.json()
		except Exception:
			return []
	
	def clear_cache(self) -> None:
		self._results_cache.clear()
		self._demo_data = None
		self._session_id = None
