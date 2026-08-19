from PIL import Image

def message_to_binary(data: bytes) -> str:
    """Convert bytes into a string of 0s and 1s."""
    return ''.join(format(byte, '08b') for byte in data)

def binary_to_bytes(binary_str: str) -> bytes:
    """Convert a string of 0s and 1s back into bytes."""
    byte_chunks = [binary_str[i:i+8] for i in range(0, len(binary_str), 8)]
    return bytes(int(b, 2) for b in byte_chunks)

def hide_data(image_path: str, secret_bytes: bytes, output_path: str):
    """
    Hides secret_bytes inside the image at image_path,
    and saves the result to output_path.
    """
    img = Image.open(image_path)
    img = img.convert('RGB')  # ensure consistent 3-channel format
    pixels = img.load()
    width, height = img.size

    # First, store the LENGTH of our data (as 32 bits) so we know
    # exactly how many bits to read back out later.
    data_len = len(secret_bytes)
    len_binary = format(data_len, '032b')  # 32-bit binary string
    data_binary = len_binary + message_to_binary(secret_bytes)

    if len(data_binary) > width * height * 3:
        raise ValueError("Image too small to hold this data!")

    binary_index = 0
    for y in range(height):
        for x in range(width):
            if binary_index >= len(data_binary):
                break
            r, g, b = pixels[x, y]
            channels = [r, g, b]

            for c in range(3):
                if binary_index < len(data_binary):
                    # Replace the last bit of this channel with our secret bit
                    channels[c] = (channels[c] & ~1) | int(data_binary[binary_index])
                    binary_index += 1

            pixels[x, y] = tuple(channels)
        if binary_index >= len(data_binary):
            break

    img.save(output_path)

def extract_data(image_path: str) -> bytes:
    """
    Extracts hidden bytes from an image previously created with hide_data().
    """
    img = Image.open(image_path)
    img = img.convert('RGB')
    pixels = img.load()
    width, height = img.size

    # First, read the 32-bit length header
    bits = []
    total_bits_needed = 32
    bit_count = 0

    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            for c in (r, g, b):
                bits.append(str(c & 1))
                bit_count += 1
                if bit_count == total_bits_needed:
                    break
            if bit_count == total_bits_needed:
                break
        if bit_count == total_bits_needed:
            break

    data_len = int(''.join(bits), 2)  # this many BYTES follow
    total_bits_needed = 32 + data_len * 8

    # Now read the rest, continuing from where we left off
    bits = []
    bit_count = 0
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            for c in (r, g, b):
                bits.append(str(c & 1))
                bit_count += 1
                if bit_count == total_bits_needed:
                    break
            if bit_count == total_bits_needed:
                break
        if bit_count == total_bits_needed:
            break

    all_bits = ''.join(bits)
    data_bits = all_bits[32:32 + data_len * 8]
    return binary_to_bytes(data_bits)
def get_capacity(image_path: str) -> int:
    """
    Returns the maximum number of BYTES that can be hidden in this image,
    accounting for the 32-bit length header we store.
    """
    img = Image.open(image_path)
    img = img.convert('RGB')
    width, height = img.size
    total_bits = width * height * 3
    usable_bits = total_bits - 32  # reserve 32 bits for the length header
    return usable_bits // 8