import logging
from hashlib import sha256
import hashlib
import re
import sys
import arrow

from fastapi import status
from fastapi.responses import JSONResponse

from google.ads.googleads.errors import GoogleAdsException

from src.elsa_ads.googleads.google_ads_client import client

logger = logging.getLogger(__name__)

# [START upload_conversion_with_identifiers]
def main(
    client,
    customer_id,
    conversion_action_id,
    email_address,
    phone,
    conversion_date_time,
    conversion_value,
    order_id,
):
    """The main method that creates all necessary entities for the example.

    Args:
        client: An initialized GoogleAdsClient instance.
        customer_id: The client customer ID string.
        conversion_action_id: The ID of the conversion action to upload to.
        email_address: The email address for the conversion.
         conversion_date_time: The the date and time of the conversion (should be
            after the click time). The format is 'yyyy-mm-dd hh:mm:ss+|-hh:mm',
            e.g. '2021-01-01 12:32:45-08:00'.
        conversion_value: The conversion value in the desired currency.
        order_id: The unique ID (transaction ID) of the conversion.
    """
    # [START create_conversion]
    conversion_action_service = client.get_service("ConversionActionService")
    # Gets the conversion action resource name.
    conversion_action_resource_name = conversion_action_service.conversion_action_path(
        customer_id, conversion_action_id
    )
    click_conversion = client.get_type("ClickConversion")
    click_conversion.conversion_action = conversion_action_resource_name
    click_conversion.conversion_date_time = conversion_date_time
    click_conversion.conversion_value = conversion_value
    click_conversion.currency_code = "USD"

    # Sets the order ID if provided.
    if order_id:
        click_conversion.order_id = order_id

    # Creates a user identifier using the hashed email address, using the
    # normalize and hash method specifically for email addresses. If using a
    # phone number, use the "_normalize_and_hash" method instead.
    email_user_identifier = client.get_type("UserIdentifier")
    phone_user_identifier = client.get_type("UserIdentifier")
    # Creates a SHA256 hashed string using the given email address, as
    # described at https://support.google.com/google-ads/answer/9888656.
    phone_user_identifier.hashed_phone_number = normalize_and_hash(phone)
    email_user_identifier.hashed_email = normalize_and_hash_email_address(email_address)
    # Optional: Specifies the user identifier source.
    email_user_identifier.user_identifier_source = (
        client.enums.UserIdentifierSourceEnum.FIRST_PARTY
    )
    phone_user_identifier.user_identifier_source = (
        client.enums.UserIdentifierSourceEnum.FIRST_PARTY
    )
    # Adds the user identifier to the conversion.
    click_conversion.user_identifiers.append(email_user_identifier)
    click_conversion.user_identifiers.append(phone_user_identifier)

    # [END create_conversion]

    # Creates the conversion upload service client.
    conversion_upload_service = client.get_service("ConversionUploadService")
    # Uploads the click conversion. Partial failure should always be set to
    # True.
    response = conversion_upload_service.upload_click_conversions(
        customer_id=customer_id,
        conversions=[click_conversion],
        # Enables partial failure (must be true).
        partial_failure=True,
    )

    # Prints any partial errors returned.
    if response.partial_failure_error:
        logger.info(f"Partial error occurred: {customer_id}. {str(response.partial_failure_error)}")

    # Prints the result.
    result = response.results[0]

    # Only prints valid results. If the click conversion failed then this
    # result will be returned as an empty message and will be falsy.
    if result:
        logger.info(
            "Uploaded conversion that occurred at "
            f"{result.conversion_date_time} "
            f"to {result.conversion_action}."
        )
        return result
    # [END upload_conversion_with_identifiers]

# [START normalize_and_hash]
def normalize_and_hash_email_address(email_address):
    """Returns the result of normalizing and hashing an email address.

    For this use case, Google Ads requires removal of any '.' characters
    preceding "gmail.com" or "googlemail.com"

    Args:
        email_address: An email address to normalize.

    Returns:
        A normalized (lowercase, removed whitespace) and SHA-265 hashed string.
    """
    normalized_email = email_address.lower()
    email_parts = normalized_email.split("@")
    # Checks whether the domain of the email address is either "gmail.com"
    # or "googlemail.com". If this regex does not match then this statement
    # will evaluate to None.
    is_gmail = re.match(r"^(gmail|googlemail)\.com$", email_parts[1])

    # Check that there are at least two segments and the second segment
    # matches the above regex expression validating the email domain name.
    if len(email_parts) > 1 and is_gmail:
        # Removes any '.' characters from the portion of the email address
        # before the domain if the domain is gmail.com or googlemail.com.
        email_parts[0] = email_parts[0].replace(".", "")
        normalized_email = "@".join(email_parts)

    return normalize_and_hash(normalized_email)

def normalize_and_hash(s):
    """Normalizes and hashes a string with SHA-256.

    Private customer data must be hashed during upload, as described at:
    https://support.google.com/google-ads/answer/7474263

    Args:
        s: The string to perform this operation on.

    Returns:
        A normalized (lowercase, removed whitespace) and SHA-256 hashed string.
    """
    return hashlib.sha256(s.strip().lower().encode()).hexdigest()
    # [END normalize_and_hash]

def qualified_enhanced_conversion_lead(crm_id, email, phone, amount, module, **kwargs):
    try:
        customer_id = kwargs.get("customer_id")
        rate_money = kwargs.get("rate_money")
        e2_conversion_action_id = kwargs.get("e2_conversion_action_id", "")
        e6_conversion_action_id = kwargs.get("e6_conversion_action_id", "")
        email_address = email
        current_date_time = arrow.utcnow().format('YYYY-MM-DD HH:mm:ssZZ')
        conversion_value = float(amount)/rate_money

        if module == "LEAD":
            conversion_value= 31
            main(
                client,
                customer_id,
                e2_conversion_action_id,
                email_address,
                phone,
                current_date_time,
                conversion_value,
                crm_id
            )
        else:
            main(
                client,
                customer_id,
                e6_conversion_action_id,
                email_address,
                phone,
                current_date_time,
                conversion_value,
                crm_id
            )

        return f'Module {module} update on {crm_id}'
    except GoogleAdsException as ex:
        print(
            f"Request with ID '{ex.request_id}'' failed with status "
            f"'{ex.error.code().name}' and includes the following errors:"
        )
        for error in ex.failure.errors:
            print(f"\tError with message '{error.message}'.")
            logger.error(f"\tError with message '{error.message}'.")
            if error.location:
                for field_path_element in error.location.field_path_elements:
                    print(f"\t\tOn field: {field_path_element.field_name}")
        return JSONResponse(content=str(ex),
                            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
