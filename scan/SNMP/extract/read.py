# for test
snmp_v3_message = "305a02010330110204148bcf21020300ffe3040100020103041630140406800008be8030020101020101040004000400302a0406800008be80300400a21e020470bb654d0201000201003010300e060a2b060106030f010104008000"


def read_tag(iterator):
    field_length = 1
    value = next(iterator)
    is_constructed = value & 0x20
    if (value & 0x1f != 0x1f):
        return (value & 0x1f, is_constructed, field_length) # tag_number, is_constructed
    
    tag_number = 0
    
    while(True):
        tag_number *= 128
        value = next(iterator)
        field_length += 1
        tag_number += value & 0x7f
        if(value & 0x80 == 0):
            return (tag_number, is_constructed, field_length)
            
def read_length(iterator):
    field_length = 1
    value = next(iterator)
    if(value < 128):
        return value, field_length
    
    length = value & 0x7f
    
    if length == 0 :
        return None, field_length
    
    result = 0
    
    for _ in range(length):
        result *= 256
        value = next(iterator)
        field_length += 1
        result += value
        
    return result, field_length

class ASNEnd(Exception):
    def __init__(self, message = None):
        super().__init__(message)

def read_content(iterator):
    field_length = 0
    result = {}
    tag, is_constructed , tag_len = read_tag(iterator)
    field_length += tag_len
    length, length_len = read_length(iterator)
    field_length += length_len
    
    body_length = 0
    
    if tag == 0 and length == 0:
        raise ASNEnd("")
    
    body = []
    if not is_constructed:
        for _ in range(length):
            body.append(next(iterator))
        body_length = length
        field_length += body_length
        result[tag] = body
        return result, field_length
        
    while(True):
        if length != None and length <= body_length:
            break
        try:
            sub_result, sub_length = read_content(iterator)

            body_length += sub_length
            body.append(sub_result)
        except ASNEnd:
            break
        
    result[tag] = body

    assert length == None or body_length == length
    
    field_length += body_length
    
    return result, field_length


def decode(message):
    
    message = bytes.fromhex(message)

    message_iterator = (item for item in message)

    message = read_content(message_iterator)
            
    usmSecurityParameters = message[0][16][2][4]

    # print(usmSecurityParameters)

    message = read_content(iter(usmSecurityParameters))
            
    # print(message)
            
    enginid = message[0][16][0][4]


    boots = message[0][16][1][2]

    time = message[0][16][2][2]


    def base256(list):
        result = 0
        for item in list:
            result *= 256
            result += item
        return result

        
    return (bytes(enginid).hex(), base256(boots), base256(time))



    
        
if __name__ == "__main__":
    decode(snmp_v3_message)