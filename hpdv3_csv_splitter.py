import pandas
import os
from dotenv import load_dotenv
load_dotenv()

entire_dataset = pandas.read_csv(os.getenv('HPDV3_SUBSET_PATH'))

rule_refiner_dataset = entire_dataset.sample(n=1000, random_state=42)
autorule_dataset = entire_dataset.drop(rule_refiner_dataset.index)

# write out to files
rule_refiner_dataset.to_csv(os.getenv('HPDV3_RULE_REFINER_PATH'))
autorule_dataset.to_csv(os.getenv('HPDV3_AUTORULE_PATH'))


print('done splitting 1000 entires for rule refiner.')