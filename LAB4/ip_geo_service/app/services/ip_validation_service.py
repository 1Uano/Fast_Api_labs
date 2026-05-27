from __future__ import annotations

import ipaddress

from app.core.exceptions import InvalidIPAddressException


class IPValidationService:
    @staticmethod
    def normalize(ip_address: str) -> str:
        try:
            normalized_ip = ipaddress.ip_address(ip_address.strip())
        except ValueError as exc:
            raise InvalidIPAddressException() from exc
        return str(normalized_ip)
