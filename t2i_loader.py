import pandas as pd
from PIL import Image
import os

t2i_root = './t2i'

df = pd.read_parquet(os.path.join(t2i_root, 't2i_1k.parquet'))

def load_image_into_bytes(img_path: str) -> bytes:
    with open(img_path, 'rb') as fr:
        return fr.read()
    
# Display the first few rows of the DataFrame
def prepare_data(row):
    # inject image data
    t2i_img_root = os.path.join(t2i_root, 'image/')
    img_a = load_image_into_bytes(os.path.join(t2i_img_root, f'{(row['id'])}_a.png'))
    img_b = load_image_into_bytes(os.path.join(t2i_img_root, f'{(row['id'])}_b.png'))
    
    # transform winner into goal
    winner = 1 if row['winner'] == 'model_a' else 0
    return (img_a, img_b, winner)

print('[t2i] loading T2I data...')
t2i_data = (df.loc[:,['id','winner']]).apply(prepare_data, axis=1)
print('[t2i] T2I loaded.')