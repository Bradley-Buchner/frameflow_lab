"""[FrameFlow-Lab] Computes and saves an exponential moving average of model weights.
"""
import torch
from pytorch_lightning import Callback


class WeightEMA(Callback):

    def __init__(self, decays):
        self.decays = [float(d) for d in decays]
        assert self.decays and all(0 < d < 1 for d in self.decays), f'bad EMA decays: {decays}'
        self._ema = {}

    def on_train_start(self, trainer, pl_module):
        # Requires one optimizer step per batch
        assert trainer.accumulate_grad_batches == 1, 'WeightEMA does not support gradient accumulation'
        self._ema = {d: avg for d, avg in self._ema.items() if d in {str(x) for x in self.decays}}
        weights = pl_module.state_dict()
        for d in self.decays:
            start = self._ema.get(str(d), weights)
            self._ema[str(d)] = {k: start[k].detach().clone().to(v.device) for k, v in weights.items()}

    @torch.no_grad()
    def on_train_batch_end(self, trainer, pl_module, outputs, batch, batch_idx):
        weights = pl_module.state_dict()
        for d in self.decays:
            average = self._ema[str(d)]
            for k, v in weights.items():
                if v.is_floating_point():
                    average[k].lerp_(v, 1 - d)
                else:
                    average[k].copy_(v)

    def on_save_checkpoint(self, trainer, pl_module, checkpoint):
        checkpoint['ema_state_dicts'] = {
            d: {k: v.detach().cpu().clone() for k, v in average.items()} for d, average in self._ema.items()}

    def on_load_checkpoint(self, trainer, pl_module, checkpoint):
        self._ema = dict(checkpoint.get('ema_state_dicts', {}))