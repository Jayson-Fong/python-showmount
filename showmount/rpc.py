import socket
from typing import Optional, Union

from . import constants
from . import util


def build_call_body(
    xid: int,
    program: int,
    version: int,
    procedure: int,
    body: Union[bytes, bytearray] = b"",
    cred_flavor: int = constants.AuthFlavor.NONE,
    cred_body: Union[bytes, bytearray] = b"",
    verf_flavor: int = constants.AuthFlavor.NONE,
    verf_body: Union[bytes, bytearray] = b"",
) -> bytearray:
    """
    Creates a CALL message body.

    Derived from IETF RFC 5531.

    :param xid:
    :param program:
    :param version:
    :param procedure:
    :param body:
    :param cred_flavor:
    :param cred_body:
    :param verf_flavor:
    :param verf_body:
    :return:
    """

    call_body: bytearray = bytearray()

    # Transaction ID
    call_body += util.encode_uint(xid)

    # CALL message type
    call_body += util.encode_uint(constants.MessageType.CALL)

    # RPC version must equal 2
    call_body += util.encode_uint(2)

    # Program
    call_body += util.encode_uint(program)

    # Version
    call_body += util.encode_uint(version)

    # Procedure
    call_body += util.encode_uint(procedure)

    # Credential
    call_body += util.encode_uint(cred_flavor)
    call_body += util.encode_uint(len(cred_body))
    call_body += cred_body

    # Verifier
    call_body += util.encode_uint(verf_flavor)
    call_body += util.encode_uint(len(verf_body))
    call_body += verf_body

    return call_body + body


def build_portmapper_request(
    xid: int,
    program: int,
    version: int,
    protocol: int,
    portmapper_version: int = 2,
):
    """
    Creates a body for the portmapper protocol.

    Derived from IETF RFC 1833.

    :param xid:
    :param program:
    :param version:
    :param protocol:
    :param portmapper_version:
    :return:
    """

    request_body: bytearray = bytearray(
        b"".join(
            (
                util.encode_uint(program),
                util.encode_uint(version),
                util.encode_uint(protocol),
                # RFC 1833: The "port" field of the argument is ignored.
                util.encode_uint(0),
            )
        )
    )

    return build_call_body(
        xid,
        constants.RPCProgram.PORTMAPPER,
        portmapper_version,
        constants.PortMapperProcedure.GETPORT,
        request_body,
    )


def parse_portmap_reply(data: bytes) -> Optional[int]:
    """Extract port number from Portmapper reply."""
    offset = 0
    _, offset = util.decode_uint(data, offset)  # transaction id
    msg_type, offset = util.decode_uint(data, offset)
    if msg_type != 1:
        return None
    offset += 4 + 8 + 4  # skip reply_stat + verifier + accept_stat
    port, _ = util.decode_uint(data, offset)
    return port if port > 0 else None


def query_portmapper(
    xid: int,
    program: int,
    version: int,
    host: str,
    port: int = 111,
    portmapper_version: int = 2,
    udp: bool = True,
    timeout: Optional[float] = 5.0,
    buffer_size: int = 4096,
):
    if udp:
        socket_type: int = socket.SOCK_DGRAM
        protocol = constants.IPProtocol.UDP
    else:
        socket_type: int = socket.SOCK_STREAM
        protocol = constants.IPProtocol.TCP

    request = build_portmapper_request(
        xid, program, version, protocol, portmapper_version=portmapper_version
    )

    last_error: Optional[Exception] = None
    for res in socket.getaddrinfo(host, port, 0, socket_type):
        # noinspection SpellCheckingInspection
        family, socktype, proto, cannonname, sockaddr = res
        del cannonname

        with socket.socket(family, socktype, proto) as sock:
            sock.settimeout(timeout)

            try:
                if udp:
                    sock.sendto(request, sockaddr)
                else:
                    sock.connect(sockaddr)
                    sock.send(request)

                return parse_portmap_reply(util.recv_query_results(sock, buffer_size))
            except socket.error as e:
                last_error = e

    if last_error is None:
        raise RuntimeError(f"No addresses found for {host}")

    raise last_error
