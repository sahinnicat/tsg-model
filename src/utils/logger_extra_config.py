extra_config = {
    key: {
        "level": "INFO",
        "handlers": ["console"],
        "propagate": False,
        "disabled": True
    }
    for key in [
        "smbprotocol.open",
        "smbprotocol.tree",
        "smbprotocol.session",
        "smbprotocol.connection",
        "smbprotocol.transport",
        "openai._base_client",
    ]
}
