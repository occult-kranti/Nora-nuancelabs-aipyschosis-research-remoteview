"""Interactive offline demonstration. No hidden information or access to Nuance."""
import argparse
from pathlib import Path
from fit import NAMES, WEIGHTS, SCENES, MODES, LETTERS, prompt, torch, np
from transformers import AutoModelForSeq2SeqLM, AutoModelForCausalLM, AutoTokenizer
from design import digest

@torch.inference_mode()
def classify(src, heads, family, row):
    folder=src/NAMES[family]
    if digest(folder/'model.safetensors')!=WEIGHTS[family]:raise ValueError('Unexpected weights')
    flan=family=='flan'
    tok=AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
    cls=AutoModelForSeq2SeqLM if flan else AutoModelForCausalLM
    base=cls.from_pretrained(folder,torch_dtype=torch.float32,local_files_only=True,
                             trust_remote_code=False,use_safetensors=True).eval()
    msg=prompt(row)
    if not flan:
        msg=tok.apply_chat_template([{'role':'user','content':msg}],tokenize=False,add_generation_prompt=True)
    inputs=tok(msg,add_special_tokens=flan,return_tensors='pt',return_token_type_ids=False)
    if inputs.input_ids.shape[1]>200:raise ValueError('Provide a short sensory clue')
    if flan:
        z=base(**inputs,decoder_input_ids=torch.zeros((1,1),dtype=torch.long),
               use_cache=False,output_hidden_states=True).decoder_hidden_states[-1][0,0]
    else:z=base.model(**inputs,use_cache=False).last_hidden_state[0,-1]
    ids=[tok.encode(l,add_special_tokens=False)[0] for l in LETTERS]
    native=int(torch.argmax(base.lm_head.weight[ids]@z))
    with np.load(heads/(family+'-head.npz'),allow_pickle=False) as head:
        v=(z.numpy()-head['mean'])/head['scale']
        fitted=int(np.argmax(v@head['weights'].T+head['offset']))
    return SCENES[native],SCENES[fitted]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('model_dir',type=Path)
    p.add_argument('--heads',type=Path,default=Path(__file__).resolve().parent/'run')
    p.add_argument('--code',type=int,default=617293)
    p.add_argument('--mode',choices=MODES,default='Intuitive')
    p.add_argument('--cue',default='none')
    a=p.parse_args()
    if not 100000<=a.code<=999999:p.error('Use a six-digit code')
    row=dict(code=a.code,mode=a.mode,cue=a.cue)
    torch.set_num_threads(1)
    print('Free practice only. The models always guess even when there is no information.')
    print(prompt(row))
    for family in NAMES:
        native,trained=classify(a.model_dir,a.heads,family,row)
        print(f'{NAMES[family]} | native = {native} | fitted = {trained}',flush=True)

if __name__=='__main__':main()
