import {doubleSpend,selfishMining} from './engines.mjs';
self.onmessage=({data})=>{try{self.postMessage({result:data.engine===1?doubleSpend(data.params):selfishMining(data.params)});}catch(e){self.postMessage({error:e.message});}};
