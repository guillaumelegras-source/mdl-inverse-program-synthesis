import time
from src.synthesis.enumerative import EnumerativeSynthesizer
from src.synthetic.generator_v2 import GeneratorV2Suite

t0 = time.time()
p = GeneratorV2Suite.generate_family_problem("F02_RATIONAL_CROSS_RATIO", seed=1000, num_train=6, num_test=2)
synthesizer = EnumerativeSynthesizer()
res = synthesizer.synthesize_with_mdl(p.train_pairs, p.test_pairs, noise_rate=p.noise_rate)
t1 = time.time()
print(f"Single synthesis time: {(t1 - t0)*1000:.2f} ms")
