from reedsolo import RSCodec, ReedSolomonError
import random


with open ("burstsample.txt","rb") as f:       # gives bytes of each character
   text_file = f.read()                      
RS = RSCodec(32)   #sets the extra bits of RS to 32
Encoded = RS.encode(text_file)      # added extra bytes

def interleave(data):
    padded = bytearray(data)
    interleaved = bytearray()
    addedbytes = (255-len(padded)%255)%255
    for i in range (addedbytes):
        padded.append(0)
    groups = len(padded)//255
    for i in range (255):
        for j in range (groups):
            interleaved.append(padded[j*255 + i])
    return interleaved

def deinterleave(interleaved_data):
    corrected = bytearray()
    groups = len(interleaved_data)//255
    for i in range (groups):
        for j in range (255):
            corrected.append(interleaved_data[j*groups+i])
    return corrected     
                    
        

    

def apply_burst_errors(burst_length, data):
    start = random.randint(0,len(data)-burst_length)
    for i in range (burst_length):
        changed = random.randint(0,255)
        while (data[start + i] == changed):       #changes until it's different
            changed = random.randint(0,255)
        data[start+i] = changed
    return data

def RS_decode(byte_array):  #returns true or false based on success/ not success
    try: 
        Recovered = RS.decode(byte_array) #decodes it, stores in recoevered
        return (Recovered[0] == text_file) #prints true or false based on if stored matches
    except ReedSolomonError: #if too many errors to even reach, give false.
        return (False)

def repetition (text): #repetition code: triples text: 
   rep = text * 3
   return bytearray(rep)

def rep_decode (rep): # decodes correct message (tries)
   result = bytearray()
   x = len(rep) // 3
   for index in range(x): 
        if rep[index] == rep[x+index]:
            result.append(rep[index])
        elif rep[x+index] == rep[2*x+index]:
           result.append(rep[x+index])
        else:
            result.append(rep[index])
   return (result == text_file)


def int_decoder (burst_length, data):
    return deinterleave(apply_burst_errors(burst_length,interleave(data)))[:len(Encoded)]



print(f"{'burst':<8}{'RS':<10}{'RS+Interleave':<16}{'Repetition':<12}") # makes the table
print("-" * 46)
trials = 200 
for burst_length in [16,24,32,48,100,200,256,300]: #loops through each p
    RS_success = 0 
    RS_int_success = 0
    Rep_success = 0
    for runs in range(trials):
        Test = bytearray(Encoded) #place holder for RS encrypted
        Test = apply_burst_errors(burst_length,Test) #applies errors to the place holder
        if RS_decode(Test): #decodes place holder
            RS_success += 1
        if rep_decode(apply_burst_errors(burst_length,repetition(text_file))): # doesn't change anything but a temporary thing in memory
            Rep_success += 1
        if RS_decode(int_decoder(burst_length, Encoded)):
            RS_int_success += 1


    print(f"{burst_length:<8}{RS_success / trials:<10.1%}{RS_int_success / trials:<16.1%}{Rep_success / trials:<12.1%}") 
print()
print(f"RS overhead: {(len(Encoded) - len(text_file)) / len(text_file):.1%}")
print(f"RS+Interleave overhead: {(len(interleave(Encoded)) - len(text_file)) / len(text_file):.1%}")
print(f"Repetition overhead: {(len(repetition(text_file)) - len(text_file)) / len(text_file):.1%}")