import requests
from datetime import timedelta, datetime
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

    def _make_request(self, endpoint: str, params=None):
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

    def get_balance(self):
        response = self._make_request(self.ENDPOINTS['balance'])
        data = []
        if response and isinstance(response, dict) and 'data' in response and response['data']:
            for key, value in response['data'].items():
                data.append([key, str(value)])
        return data

    def get_customer_info(self):
        response = self._make_request(self.ENDPOINTS['customer_info'])
        data = []
        if response and isinstance(response, dict) and 'data' in response and response['data']:
            for key, value in response['data'].items():
                data.append([key, str(value)])
        return data

    def get_recharge_history(self):
        end_date = datetime.now()
        start_date = end_date - timedelta(days=self.DEFAULT_HISTORY_DAYS)
        params = {
            'dateFrom': start_date.strftime("%Y-%m-%d"),
            'dateTo': end_date.strftime("%Y-%m-%d"),
        }
        response = self._make_request(self.ENDPOINTS['recharge_history'], params)
        headers = ['rechargeDate', 'totalAmount', 'vat', 'energyAmount']
        data = []
        if response and isinstance(response, dict) and 'data' in response and response['data']:
            for r in response['data']:
                data.append([
                    r.get('rechargeDate', ''),
                    r.get('totalAmount', ''),
                    r.get('VAT', ''),
                    r.get('energyAmount', ''),
                ])
        return data, headers

    def get_monthly_consumption(self):
        end_date = datetime.now()
        start_date = end_date - timedelta(days=self.DEFAULT_HISTORY_DAYS)
        params = {
            'monthFrom': start_date.strftime("%Y-%m"),
            'monthTo': end_date.strftime("%Y-%m"),
        }
        response = self._make_request(self.ENDPOINTS['monthly_consumption'], params)
        headers = ['month', 'consumedTaka', 'consumedUnit', 'maximumDemand']
        data = []
        if response and isinstance(response, dict) and 'data' in response and response['data']:
            for c in response['data']:
                data.append([
                    c.get('month', ''),
                    c.get('consumedTaka', ''),
                    c.get('consumedUnit', ''),
                    c.get('maximumDemand', ''),
                ])
        return data, headers
