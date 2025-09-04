test = "80000009030000a6ca855500"

def analyse_engine_id(eid):
    assert(isinstance(eid, bytes))
    
    if len(eid) < 4:
        return {"type" : "too_short", "data" : ()}
    
    if eid[0] < 128:
        return {
            "type" : "legacy_format",
            "data" : (eid[0:4], eid[4:])
        }
        
    iana_number = 0
    iana_number *= 256
    iana_number += eid[3] 
    iana_number *= 256
    iana_number += eid[2] 
    iana_number *= 256
    iana_number += eid[1] 
    iana_number *= 256
    iana_number += eid[0] - 128

    type_id = eid[4] if len(eid) >= 5 else 0
    
    # rfc3411, page 43
    #   0     - reserved, unused.

    #   1     - IPv4 address (4 octets)
    #           lowest non-special IP address

    #   2     - IPv6 address (16 octets)
    #           lowest non-special IP address

    #   3     - MAC address (6 octets)
    #           lowest IEEE MAC address, canonical
    #           order

    #   4     - Text, administratively assigned
    #           Maximum remaining length 27

    #   5     - Octets, administratively assigned
    #           Maximum remaining length 27

    #   6-127 - reserved, unused

    # 128-255 - as defined by the enterprise
    #           Maximum remaining length 27
    
    if type_id == 1:
        return {
            "type" : "ipv4",
            "data" : (eid[0:4], eid[5:])
        }
    
    if type_id == 2:
        return {
            "type" : "ipv6",
            "data" : (eid[0:4], eid[5:])
        }
        
    if type_id == 3:
        return {
            "type" : "mac",
            "data" : (eid[0:4], eid[5:])
        }

    if type_id == 4:
        return {
            "type" : "text",
            "data" : (eid[0:4], eid[5:])
        }


    if type_id == 5:
        return {
            "type" : "octet",
            "data" : (eid[0:4], eid[5:])
        }
        
    return {
        "type" : "error",
        "data" : (eid[0:4], "".encode())
    }

    
    
    
     
if __name__ == "__main__":
    path = "../output/ok_result.json"
    import json
    # import binascii
    
    ok_result = json.load(open(path, "r"))
    
    for ip in ok_result:
        engine_id = ok_result[ip]["data"][0]
        engine_id = bytes.fromhex(engine_id)
        print(analyse_engine_id(engine_id))
    
    

