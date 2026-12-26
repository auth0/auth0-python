import json
from typing import Any, Dict, List, Optional, Union

from .base import AuthenticationBase



class PushedAuthorizationRequests(AuthenticationBase):
    """Pushed Authorization Request (PAR) endpoint"""

    def pushed_authorization_request(
        self,
        response_type: str,
        redirect_uri: str,
        authorization_details: Optional[Union[str, List[Dict]]] = None,
        **kwargs,
    ) -> Any:
        """Send a Pushed Authorization Request (PAR).

        Args:
             response_type (str): Indicates to Auth0 which OAuth 2.0 flow you want to perform.
             redirect_uri (str): The URL to which Auth0 will redirect the browser after authorization has been granted
             by the user.
             authorization_details (str, list of dict, optional): JSON string or a list of dictionaries representing
             Rich Authorization Requests (RAR) details. See: https://datatracker.ietf.org/doc/html/rfc9396
             **kwargs: Other fields to send along with the PAR.
             For JAR requests, requests parameter should be send with the JWT as the value. See: https://datatracker.ietf.org/doc/html/rfc9126#name-the-request-request-paramet

        See: https://www.rfc-editor.org/rfc/rfc9126.html
        """
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "response_type": response_type,
            "redirect_uri": redirect_uri,
            **kwargs,
        }

        if authorization_details is not None:
            if isinstance(authorization_details, str):
                data["authorization_details"] = authorization_details
            elif isinstance(authorization_details, list):
                data["authorization_details"] = json.dumps(authorization_details)
            else:
                raise ValueError(
                    "authorization_details must be a JSON string or a list of dictionaries"
                )

        return self.authenticated_post(
            f"{self.protocol}://{self.domain}/oauth/par",
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
