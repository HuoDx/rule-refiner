import pandas as pd
from PIL import Image
import os
from dotenv import load_dotenv
load_dotenv()
import random

hpdv3_root = './images'

df = pd.read_csv(os.getenv('HPDV3_RULE_REFINER_PATH'))

def load_image_into_bytes(img_path: str) -> bytes:
    with open(img_path, 'rb') as fr:
        return fr.read()
    
# Display the first few rows of the DataFrame
def prepare_data(row):
    # inject image data
    img_a = load_image_into_bytes(os.path.join(hpdv3_root, row['path1']))
    img_b = load_image_into_bytes(os.path.join(hpdv3_root, row['path2']))
    
    # transform winner into goal
    winner = 1 
    
    # de-bias: flip about 50% of the data
    if random.random() <= 0.5:
        winner = 0
        img_a, img_b = img_b, img_a
    
    return (img_a, img_b, winner)

print('[t2i] loading T2I data...')
t2i_data = df.apply(prepare_data, axis=1)
print('[t2i] T2I loaded.')