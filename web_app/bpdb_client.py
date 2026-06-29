import requests


class BPDBClient:
    BASE_URL = "http://202.51.186.182:33262/api/v1"

    def __init__(self, token=None):
        self.token = token

    def send_otp(self, phone_number):
        url = f"{self.BASE_URL}/generate-otp?phone={phone_number}"
        response = requests.post(url, timeout=30)
        response.raise_for_status()
        return response.json()

    def login(self, phone_number, otp):
        url = f"{self.BASE_URL}/validate-otp?phone={phone_number}&otp={otp}"
        response = requests.post(url, timeout=30)
        response.raise_for_status()
        data = response.json()
        if data.get("message") == "OTP verified successfully":
            self.token = data.get("token")
            return self.token
        raise Exception("OTP verification failed")

    def _auth_headers(self):
        return {"Authorization": f"Bearer {self.token}"}

    def consumer_info(self):
        url = f"{self.BASE_URL}/auth/consumer"
        response = requests.get(url, headers=self._auth_headers(), timeout=30)
        response.raise_for_status()
        prepaid = response.json()["user"]["prepaid_data"]
        fields = [
            "division", "meterType", "accountType", "sndDivision",
            "sanctionLoad", "customerName", "customerAddress", "tariffCategory"
        ]
        return [[k, str(prepaid.get(k, ""))] for k in fields]

    def recharge_info(self, customer_number, meter_number):
        url = f"{self.BASE_URL}/prepaid-consumer-info?customer_number={customer_number}%2C&meter_number={meter_number}"
        response = requests.post(url, headers=self._auth_headers(), timeout=30)
        response.raise_for_status()
        orders = response.json()["message"]["orders"]["order"]
        headers = ["date", "grossAmount", "energyCost", "tokens"]
        data = []
        for o in orders:
            data.append([
                o.get("date", ""),
                o.get("grossAmount", ""),
                o.get("energyCost", ""),
                o.get("tokens", "")
            ])
        return data, headers
