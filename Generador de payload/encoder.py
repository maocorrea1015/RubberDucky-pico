import sys
import struct

def encode_payload(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    with open(output_file, 'wb') as f:
        for line in lines:
            line = line.strip()
            if not line or line.startswith('REM'):
                continue
            f.write(line.encode('utf-8') + b'\n')
    
    print(f"Payload creado: {output_file}")

if __name__ == "__main__":
    encode_payload('payload.txt', 'payload.dd')