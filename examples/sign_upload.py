# Create an Etch e-sign packet from your own PDF via the Anvil API: upload
# the file, place the fields on it, and send it to a signer.
# Docs: https://www.useanvil.com/docs/api/e-signatures#uploading-a-new-pdf
#
# Run this from the project root:
# ANVIL_API_KEY=YOUR_KEY SIGNER_EMAIL=your.real.email@example.com \
#   python examples/sign_upload.py
#
# A signature request email is sent to SIGNER_EMAIL, so use your real email
# address. The new packet also appears in your dashboard's e-sign area.


import os

from python_anvil.api import Anvil
from python_anvil.api_resources.mutations.create_etch_packet import (
    CreateEtchPacket,
)
from python_anvil.api_resources.payload import (
    DocumentUpload,
    EtchSigner,
    SignatureField,
    SignerField,
)


API_KEY = os.environ.get("ANVIL_API_KEY")
SIGNER_NAME = "Testy Signer"
SIGNER_EMAIL = os.environ.get("SIGNER_EMAIL") or ""

# The PDF to upload. A blank page is included here; set PDF_PATH to point
# this at your own file.
PDF_PATH = os.environ.get("PDF_PATH") or "./examples/pdf/blank_8_5x11.pdf"


def main():
    if not SIGNER_EMAIL:
        raise SystemExit("Set SIGNER_EMAIL to your email address")

    anvil = Anvil(api_key=API_KEY)

    # The packet is ready to send: an email goes to the signer. Pass
    # `is_draft=True` to review it in your dashboard first. Test packets use
    # development signatures and do not count toward your billed packets
    # (`is_test=True` is the default).
    packet = CreateEtchPacket(
        name=f"Uploaded PDF - {SIGNER_NAME}",
        signature_email_subject="Please sign this document",
        is_draft=False,
    )

    # Upload your own PDF, rather than referencing a template. The `id` is
    # your own name for this file, used by the signer fields below.
    # `prepare_graphql_file` takes a path, bytes or an open file, and
    # streams it to the API rather than reading it into memory.
    uploaded_pdf = DocumentUpload(
        id="uploadedPdf",
        title="Please sign this document",
        file=Anvil.prepare_graphql_file(PDF_PATH),
        # Where each field sits on the uploaded PDF, in points from the
        # top-left of the page. Set up a template in the dashboard instead
        # to place fields visually.
        fields=[
            SignatureField(
                id="signature1",
                type="signature",
                page_num=0,
                rect={"x": 100, "y": 100, "width": 250, "height": 50},
            ),
            SignatureField(
                id="signatureDate1",
                type="signatureDate",
                page_num=0,
                rect={"x": 400, "y": 100, "width": 100, "height": 50},
            ),
        ],
    )
    packet.add_file(uploaded_pdf)

    # `signer_type="email"` sends the signature request email automatically.
    # The signer clicks through these fields in this order.
    signer = EtchSigner(
        name=SIGNER_NAME,
        email=SIGNER_EMAIL,
        signer_type="email",
        fields=[
            SignerField(
                file_id="uploadedPdf",
                field_id="signature1",
            ),
            SignerField(
                file_id="uploadedPdf",
                field_id="signatureDate1",
            ),
        ],
    )
    packet.add_signer(signer)

    created = anvil.create_etch_packet(payload=packet)["createEtchPacket"]

    print(f"Created packet {created['eid']} from {PDF_PATH}")
    print("Visit it on your dashboard:", created["detailsURL"])
    print("A signature request was emailed to", SIGNER_EMAIL)


if __name__ == "__main__":
    main()
