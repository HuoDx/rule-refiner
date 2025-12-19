Rule Refiner
===

## Dataset Preparation

The current version uses HPDv3 as the main dataset, and uses a customized AutoRule for rule extraction.

First, configure `.env` by making a copy of `.env.example` into `.env`, and then add your Gemini API key; also configure appropriate access for HuggingFace.

Then, use function `prepare_filtered_dataset` in `utils.py` to generate a csv subset (since the full HPDv3 is too big for most cases).

After that, use `hpdv3_csv_splitter.py` to split into dataset for AutoRule and RuleRefiner. You will need to configure appropriate `.env` variables for this to work Notice that normally the rule for RuleRefiner should WAY SMALLER than rules for AutoRule.

Now we can begin continuous refining.

## Continuous Refining

The continuous refining process uses a pub/sub structure. The pub side utilizes AutoRule to generate rules and write into a UNIX named pipe, while on the sub side a feeder pulls rules from that pipe. If one side's speed mismatches the other side, the pipe will block to allow synchronization. 

To spin this up, first make a named pipe:

`mkfifo rulelist`

configure this named pipe in `.env`: see line `RULE_PROVIDER=./rulelist`

Then, use:

`python3 rule_refiner.py`

`python3 run_autorule_hpdv3.py --num-examples 128 --rules-out rulelist --loop`

to start refining.
