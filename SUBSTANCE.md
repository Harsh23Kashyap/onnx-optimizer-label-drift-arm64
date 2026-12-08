# Substance

## What an expert learns

On Apple arm64 with onnxruntime 1.20.1, the default onnxoptimizer passes leave ResNet50-caffe2's top-10 labels unchanged on 0 of 120 images (upper bound 3.10%), so the 13% the paper reports depends on something in its setup that this run did not include, such as the x86 CPU, the newer runtime or the ILSVRC2017 inputs.

## Strongest objection

The run changed several things at once: the CPU architecture, the runtime version, the image set and the preprocessing. A zero result therefore says the reported rate does not carry over to this setup, but it cannot say which change removed it. Imagenette's 10 well-separated classes may also have fewer images whose top-10 scores are near-ties, which is where small numeric shifts would reorder labels.

## Auditor verdict

Accept. All 11 claims in claims.json resolve to their evidence (summary, validator and rerun records agree at 0 of 120 for every comparison), the verdict follows the sealed rule, and the strongest objection above is stated on the site and in the email. The result is a non-reproduction on this setup only; it makes no statement about the paper's own platform.
