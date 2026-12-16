import boto3

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend


class AmazonSESEmailBackend(BaseEmailBackend):

    def __init__(self, alias="default", **kwargs):
        super().__init__(**kwargs)

        self.client = boto3.client(
            "sesv2",
            region_name=settings.AWS_SES_REGION_NAME
        )

    def send_messages(self, email_messages):
        if not email_messages:
            return 0

        sent_count = 0

        for message in email_messages:
            try:
                body = {
                    "Text": {
                        "Data": message.body,
                        "Charset": "UTF-8"
                    }
                }

                if message.alternatives:
                    html_content = message.alternatives[0][0]
                    body["Html"] = {
                        "Data": html_content,
                        "Charset": "UTF-8"
                    }

                self.client.send_email(
                    FromEmailAddress=(
                        message.from_email or settings.DEFAULT_FROM_EMAIL
                    ),
                    Destination={
                        "ToAddresses": message.to,
                        "CcAddresses": message.cc,
                        "BccAddresses": message.bcc,
                    },
                    Content={
                        "Simple": {
                            "Subject": {
                                "Data": message.subject,
                                "Charset": "UTF-8"
                            },
                            "Body": body
                        }
                    }
                )

                sent_count += 1

            except Exception:
                if not self.fail_silently:
                    raise

        return sent_count
