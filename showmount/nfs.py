import socket
from typing import List, Tuple, Optional

from . import util, rpc, constants


def build_mount_export_request(xid: int, version: int) -> bytes:
    return rpc.build_call_body(
        xid,
        constants.RPCProgram.MOUNT,
        version,
        constants.MountProcedure.EXPORT,
    )


def parse_exports_response(data: bytes) -> List[Tuple[str, List[str]]]:
    exports: List[Tuple[str, List[str]]] = []

    offset = 0
    _, offset = util.decode_uint(data, offset)  # transaction id
    msg_type, offset = util.decode_uint(data, offset)
    if msg_type != 1:
        return exports

    # For now, skip reply_stat + verifier + accept_stat
    offset += 4 + 8 + 4

    while True:
        has_entry, offset = util.decode_uint(data, offset)
        if not has_entry:
            break
        path, offset = util.decode_string(data, offset)

        clients = []
        while True:
            has_client, offset = util.decode_uint(data, offset)
            if not has_client:
                break
            client, offset = util.decode_string(data, offset)
            clients.append(client)

        exports.append((path, clients))

    return exports


def get_exports(
    xid: int,
    version: int,
    host: str,
    port: int = 111,
    portmapper_version: int = 2,
    udp: bool = True,
    timeout: Optional[float] = 5.0,
    buffer_size: int = 4096,
) -> List[Tuple[str, List[str]]]:
    port = rpc.query_portmapper(
        xid,
        constants.RPCProgram.MOUNT,
        version,
        host,
        port=port,
        portmapper_version=portmapper_version,
        udp=udp,
        timeout=timeout,
        buffer_size=buffer_size,
    )

    if not port:
        raise RuntimeError(f"Failed to acquire port on {host}")

    if udp:
        socket_type: int = socket.SOCK_DGRAM
    else:
        socket_type: int = socket.SOCK_STREAM

    request = build_mount_export_request(0x0, 3)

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

                return parse_exports_response(
                    util.recv_query_results(sock, buffer_size)
                )
            except socket.error as e:
                last_error = e

    if last_error is None:
        raise RuntimeError(f"No addresses found for {host}")

    raise last_error
