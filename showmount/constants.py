class IPProtocol:

    TCP = 6
    UDP = 17


class MessageType:

    CALL = 0
    REPLY = 1


class AuthFlavor:

    NONE = 0
    SYS = 1
    SHORT = 2
    DH = 3
    GSS = 6


class RPCProgram:
    """
    RPC Program Numbers

    Derived from https://www.iana.org/assignments/rpc-program-numbers/rpc-program-numbers.xhtml
    """

    PORTMAPPER = 100000
    MOUNT = 100005


class PortMapperProcedure:
    NULL = 0
    SET = 1
    UNSET = 2
    GETPORT = 3
    DUMP = 4
    CALLIT = 5


# noinspection SpellCheckingInspection
class MountProcedure:
    """
    https://datatracker.ietf.org/doc/html/rfc1094
    """

    NULL = 0  # void
    MNT = 1  # dirpath
    DUMP = 2  # void
    UMNT = 3  # dirpath
    UMNTALL = 4  # void
    EXPORT = 5  # void
