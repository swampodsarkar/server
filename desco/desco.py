import requests
from datetime import timedelta, datetime
from typing import List, Tuple, Dict, Any
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class DescoPrepaid:
    BASE_URL = 'https://prepaid.desco.org.bd/api/tkdes/customer'
    ENDPOINTS = {
        'customer_info': '/getCustomerInfo',
        'balance': '/getBalance',
        'monthly_consumption': '/getCustomerMonthlyConsumption',
        'recharge_history': '/getRechargeHistory'
    }
    DEFAULT_HISTORY_DAYS = 335

    def __init__(self, account_id: str) -> None:
        self.account_id = str(account_id)

    def _make_request(self, endpoint: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        if params is None:
            params = {}
        request_params = {'accountNo': self.account_id, **params}
        response = requests.get(
            f"{self.BASE_URL}{endpoint}",
            params=request_params,
            verify=False,
            timeout=30
        )
        response.raise_for_status()
        return response.json()

    def get_balance(self) -> List[List[str]]:
        response = self._make_request(self.ENDPOINTS['balance'])
        data = []
        if 'data' in response:
            for key, value in response['data'].items():
                data.append([key, str(value)])
        return data

    def get_customer_info(self) -> List[List[str]]:
        response = self._make_request(self.ENDPOINTS['customer_info'])
        data = []
        if 'data' in response:
            for key, value in response['data'].items():
                data.append([key, str(value)])
        return data

    def get_recharge_history(self) -> Tuple[List[List[str]], List[str]]:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=self.DEFAULT_HISTORY_DAYS)
        params = {
            'dateFrom': start_date.strftime("%Y-%m-%d"),
            'dateTo': end_date.strftime("%Y-%m-%d"),
        }
        response = self._make_request(self.ENDPOINTS['recharge_history'], params)
        headers = ['rechargeDate', 'totalAmount', 'vat', 'energyAmount']
        data = []
        if 'data' in response:
            for r in response['data']:
                data.append([
                    r.get('rechargeDate', ''),
                    r.get('totalAmount', ''),
                    r.get('VAT', ''),
                    r.get('energyAmount', ''),
                ])
        return data, headers

    def get_monthly_consumption(self) -> Tuple[List[List[str]], List[str]]:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=self.DEFAULT_HISTORY_DAYS)
        params = {
            'monthFrom': start_date.strftime("%Y-%m"),
            'monthTo': end_date.strftime("%Y-%m"),
        }
        response = self._make_request(self.ENDPOINTS['monthly_consumption'], params)
        headers = ['month', 'consumedTaka', 'consumedUnit', 'maximumDemand']
        data = []
        if 'data' in response:
            for c in response['data']:
                data.append([
                    c.get('month', ''),
                    c.get('consumedTaka', ''),
                    c.get('consumedUnit', ''),
                    c.get('maximumDemand', ''),
                ])
        return data, headers
