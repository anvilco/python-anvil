# Embedded e-signing via the Anvil API: create a packet whose signer signs
# inside your own app, get the URL to show them, check on the packet, and
# download its documents.
# Docs: https://www.useanvil.com/docs/api/e-signatures
#
# Run this from the project root:
# ANVIL_API_KEY=YOUR_KEY SIGNER_EMAIL=your.real.email@example.com \
#   python examples/sign_embedded.py
#
# Embedded signers are not emailed. The packet appears in your dashboard's
# e-sign area, and you show the signing URL yourself.


import os

from python_anvil.api import Anvil
from python_anvil.api_resources.mutations.create_etch_packet import (
    CreateEtchPacket,
)
from python_anvil.api_resources.payload import (
    EtchCastRef,
    EtchSigner,
    SignerField,
)


API_KEY = os.environ.get("ANVIL_API_KEY")
SIGNER_NAME = "Testy Signer"
SIGNER_EMAIL = os.environ.get("SIGNER_EMAIL") or ""

# The PDF template to sign. This is a sample template available to anyone.
# See
# https://www.useanvil.com/help/tutorials/set-up-a-pdf-template
# for details on setting up your own template.
PDF_TEMPLATE_EID = "05xXsZko33JIO6aq5Pnr"


def main():
    if not SIGNER_EMAIL:
        raise SystemExit("Set SIGNER_EMAIL to your email address")

    anvil = Anvil(api_key=API_KEY)

    # Test packets use development signatures and do not count toward your
    # billed packets (`is_test=True` is the default). An embedded packet is
    # not a draft: it has to be sent before a signing URL can be made.
    packet = CreateEtchPacket(
        name=f"Embedded signing - {SIGNER_NAME}",
        is_draft=False,
    )

    # Reference an existing PDF template from your Anvil account. The `id`
    # is your own name for this file, used by the signer fields below.
    pdf_template = EtchCastRef(
        id="sampleTemplate",
        cast_eid=PDF_TEMPLATE_EID,
    )
    packet.add_file(pdf_template)

    # Fill the PDF with data before it is sent to any signers. Keys here
    # match the field IDs configured on the PDF template.
    packet.add_file_payloads(
        "sampleTemplate",
        {"data": {"name": SIGNER_NAME, "email": SIGNER_EMAIL}},
    )

    # `signer_type="embedded"` means the signer signs through a URL you
    # show them, rather than one emailed to them.
    signer = EtchSigner(
        name=SIGNER_NAME,
        email=SIGNER_EMAIL,
        signer_type="embedded",
        fields=[
            SignerField(
                file_id="sampleTemplate",
                field_id="signature",
            )
        ],
    )
    packet.add_signer(signer)

    # 1. Create the packet. This sends it, so the signer can be let in.
    created = anvil.create_etch_packet(payload=packet)["createEtchPacket"]
    print("Created packet", created["eid"])

    # 2. Get the URL for the signer. Show it in an iframe or redirect to
    # it. The URL is short-lived: generate it when the signer is ready to
    # sign, with the id of the signer in your own system.
    sign_url = anvil.generate_etch_signing_url(
        signer_eid=created["documentGroup"]["signers"][0]["eid"],
        client_user_id="user-123",
    )
    print("Send the signer to:", sign_url)

    # 3. Check on the packet, e.g. after your app is told that signing is
    # done. Webhooks can tell you instead:
    # https://www.useanvil.com/docs/api/webhooks
    status = anvil.get_etch_packet(created["eid"])
    print(
        f"Packet status: {status['status']}, "
        f"signers remaining: {status['numberRemainingSigners']}"
    )

    # 4. Download the packet's documents as a zip. Once everyone has
    # signed, these are the signed versions.
    documents = anvil.download_documents(created["documentGroup"]["eid"])
    with open("documents.zip", "wb") as f:
        f.write(documents)

    print("Documents saved to documents.zip")


if __name__ == "__main__":
    main()
