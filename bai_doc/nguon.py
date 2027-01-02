"""Nguồn để người học tự kiểm chứng: mã dùng trong các tệp bài -> (tên, địa chỉ). Chỉ nhận trang chính thức, chuẩn, sách mở hoặc tác giả gốc."""

NGUON = {ma: (ten, url) for ma, ten, url in (o.strip().split(" | ") for o in """
bash_man | GNU: Bash reference manual | https://www.gnu.org/software/bash/manual/bash.html
shellcheck | ShellCheck | https://www.shellcheck.net/
regex_posix | GNU grep: Regular expressions | https://www.gnu.org/software/grep/manual/html_node/Regular-Expressions.html
git_book | Chacon and Straub: Pro Git | https://git-scm.com/book/en/v2
git_doc | Git reference | https://git-scm.com/docs
goldberg | Goldberg: What every computer scientist should know about floating-point arithmetic | https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html
kernel_doc | The Linux Kernel documentation | https://docs.kernel.org/
kernel_syscall | Linux kernel: Adding a new system call | https://docs.kernel.org/process/adding-syscalls.html
lkmpg | The Linux Kernel Module Programming Guide | https://sysprog21.github.io/lkmpg/
man_pages | Linux man-pages project | https://man7.org/linux/man-pages/
kernel_sched | Linux kernel: Scheduler | https://docs.kernel.org/scheduler/index.html
kernel_rt | Linux kernel: Theory of operation of PREEMPT_RT | https://docs.kernel.org/core-api/real-time/theory.html
kernel_lock | Linux kernel: Unreliable guide to locking | https://docs.kernel.org/kernel-hacking/locking.html
kernel_rcu | Linux kernel: What is RCU? | https://docs.kernel.org/RCU/whatisRCU.html
kernel_irq | Linux kernel: Generic IRQ handling | https://docs.kernel.org/core-api/genericirq.html
kernel_workqueue | Linux kernel: Workqueue | https://docs.kernel.org/core-api/workqueue.html
kernel_mm | Linux kernel: Memory allocation guide | https://docs.kernel.org/core-api/memory-allocation.html
kernel_dma | Linux kernel: Dynamic DMA mapping guide | https://docs.kernel.org/core-api/dma-api-howto.html
kernel_timers | Linux kernel: Timers | https://docs.kernel.org/timers/index.html
kernel_pm | Linux kernel: Device power management | https://docs.kernel.org/driver-api/pm/devices.html
kernel_admin | Linux kernel: Kernel command-line parameters | https://docs.kernel.org/admin-guide/kernel-parameters.html
kernel_arm64_boot | Linux kernel: Booting AArch64 Linux | https://docs.kernel.org/arch/arm64/booting.html
uboot_doc | U-Boot documentation | https://docs.u-boot.org/en/latest/
bootlin | Bootlin: Embedded Linux training materials | https://bootlin.com/docs/
kernel_vfs | Linux kernel: Overview of the virtual file system | https://docs.kernel.org/filesystems/vfs.html
kernel_debug | Linux kernel: Bug hunting | https://docs.kernel.org/admin-guide/bug-hunting.html
kernel_trace | Linux kernel: ftrace | https://docs.kernel.org/trace/ftrace.html
kernel_dyndbg | Linux kernel: Dynamic debug | https://docs.kernel.org/admin-guide/dynamic-debug-howto.html
tlpi | Kerrisk: The Linux Programming Interface | https://man7.org/tlpi/
kernel_kbuild | Linux kernel: Building external modules | https://docs.kernel.org/kbuild/modules.html
kernel_ioctl | Linux kernel: ioctl based interfaces | https://docs.kernel.org/driver-api/ioctl.html
kernel_driver_model | Linux kernel: Driver model | https://docs.kernel.org/driver-api/driver-model/index.html
kernel_platform | Linux kernel: Platform devices and drivers | https://docs.kernel.org/driver-api/driver-model/platform.html
dt_spec | Devicetree Specification | https://devicetree-specification.readthedocs.io/en/latest/
kernel_dt | Linux kernel: Linux and the devicetree | https://docs.kernel.org/devicetree/usage-model.html
kernel_i2c | Linux kernel: Implementing I2C device drivers | https://docs.kernel.org/i2c/writing-clients.html
kernel_spi | Linux kernel: Overview of Linux kernel SPI support | https://docs.kernel.org/spi/spi-summary.html
kernel_gpio | Linux kernel: GPIO descriptor consumer interface | https://docs.kernel.org/driver-api/gpio/consumer.html
kernel_iio | Linux kernel: Industrial I/O | https://docs.kernel.org/driver-api/iio/index.html
kernel_usb | Linux kernel: Writing USB device drivers | https://docs.kernel.org/driver-api/usb/writing_usb_driver.html
kernel_net | Linux kernel: NAPI | https://docs.kernel.org/networking/napi.html
kernel_blk | Linux kernel: Multi-queue block IO | https://docs.kernel.org/block/blk-mq.html
usb_nutshell | USB in a NutShell | https://www.beyondlogic.org/usbnutshell/usb1.shtml
kernel_pixfmt | Linux kernel: V4L2 image formats | https://docs.kernel.org/userspace-api/media/v4l/pixfmt.html
bt_709 | ITU-R BT.709: Parameter values for the HDTV standards | https://www.itu.int/rec/R-REC-BT.709
itu_h264 | ITU-T H.264: Advanced video coding | https://www.itu.int/rec/T-REC-H.264
itu_h265 | ITU-T H.265: High efficiency video coding | https://www.itu.int/rec/T-REC-H.265
ffmpeg_doc | FFmpeg documentation | https://ffmpeg.org/documentation.html
kernel_drm | Linux kernel: Kernel mode setting | https://docs.kernel.org/gpu/drm-kms.html
kernel_v4l2 | Linux kernel: Video for Linux API | https://docs.kernel.org/userspace-api/media/v4l/v4l2.html
libcamera | libcamera | https://libcamera.org/
kernel_alsa | Linux kernel: Writing an ALSA driver | https://docs.kernel.org/sound/kernel-api/writing-an-alsa-driver.html
alsa_lib | ALSA library: PCM interface | https://www.alsa-project.org/alsa-doc/alsa-lib/pcm.html
gst_doc | GStreamer: Application development manual | https://gstreamer.freedesktop.org/documentation/application-development/
gst_plugin | GStreamer: Plugin writer's guide | https://gstreamer.freedesktop.org/documentation/plugin-development/
yocto_doc | Yocto Project documentation | https://docs.yoctoproject.org/
yocto_ref | BitBake user manual: Syntax and operators | https://docs.yoctoproject.org/bitbake/bitbake-user-manual/bitbake-user-manual-metadata.html
tfa_doc | Trusted Firmware-A documentation | https://trustedfirmware-a.readthedocs.io/en/latest/
uboot_fit | U-Boot: FIT signature verification | https://docs.u-boot.org/en/latest/usage/fit/signature.html
rfc_editor | RFC Editor: Internet standards | https://www.rfc-editor.org/standards
bt_core | Bluetooth SIG: Core specification | https://www.bluetooth.com/specifications/specs/core-specification/
nh_wifi | Espressif: Wi-Fi driver guide | https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-guides/wifi.html
scrum_guide | The Scrum Guide | https://scrumguides.org/scrum-guide.html
litert_micro | LiteRT for Microcontrollers | https://developers.google.com/edge/litert/microcontrollers/overview
litert_lib | LiteRT for Microcontrollers: understand the C++ library | https://developers.google.com/edge/litert/microcontrollers/library
litert_build | LiteRT for Microcontrollers: build and convert models | https://developers.google.com/edge/litert/microcontrollers/build_convert
tflm_repo | tflite-micro source code | https://github.com/tensorflow/tflite-micro
flatbuffers | FlatBuffers documentation | https://flatbuffers.dev/
quant_white | Nagel et al., A White Paper on Neural Network Quantization (arXiv 2106.08295) | https://arxiv.org/abs/2106.08295
quant_jacob | Jacob et al., Integer-Arithmetic-Only Inference (arXiv 1712.05877) | https://arxiv.org/abs/1712.05877
adaround | Nagel et al., Up or Down? Adaptive Rounding (arXiv 2004.10568) | https://arxiv.org/abs/2004.10568
dfq | Nagel et al., Data-Free Quantization (arXiv 1906.04721) | https://arxiv.org/abs/1906.04721
lsq | Esser et al., Learned Step Size Quantization (arXiv 1902.08153) | https://arxiv.org/abs/1902.08153
mlperf_tiny | MLPerf Tiny benchmark (arXiv 2106.07597) | https://arxiv.org/abs/2106.07597
mlperf_tiny13 | MLCommons: MLPerf Tiny v1.3 | https://mlcommons.org/2025/09/mlperf-tiny-v1-3-tech/
edge_ai_found | EDGE AI FOUNDATION (formerly tinyML Foundation) | https://www.edgeaifoundation.org/
cmsis_nn | CMSIS-NN: neural network kernels for Cortex-M | https://github.com/ARM-software/CMSIS-NN
esp_nn | ESP-NN: optimized kernels for Espressif chips | https://github.com/espressif/esp-nn
d2l | Dive into Deep Learning | https://d2l.ai/
sk_cv | scikit-learn: cross-validation and data splits | https://scikit-learn.org/stable/modules/cross_validation.html
speech_cmd | Warden, Speech Commands (arXiv 1804.03209) | https://arxiv.org/abs/1804.03209
vww | Chowdhery et al., Visual Wake Words (arXiv 1906.05721) | https://arxiv.org/abs/1906.05721
mobilenet | Howard et al., MobileNets (arXiv 1704.04861) | https://arxiv.org/abs/1704.04861
mobilenet2 | Sandler et al., MobileNetV2 (arXiv 1801.04381) | https://arxiv.org/abs/1801.04381
attention | Vaswani et al., Attention Is All You Need (arXiv 1706.03762) | https://arxiv.org/abs/1706.03762
vit | Dosovitskiy et al., Vision Transformer (arXiv 2010.11929) | https://arxiv.org/abs/2010.11929
levit | Graham et al., LeViT (arXiv 2104.01136) | https://arxiv.org/abs/2104.01136
lsra | Wu et al., Lite Transformer with Long-Short Range Attention (arXiv 2004.11886) | https://arxiv.org/abs/2004.11886
swin | Liu et al., Swin Transformer (arXiv 2103.14030) | https://arxiv.org/abs/2103.14030
resnet | He et al., Deep Residual Learning (arXiv 1512.03385) | https://arxiv.org/abs/1512.03385
torch_cifar | PyTorch tutorial: training a classifier | https://docs.pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html
torch_doc | PyTorch documentation | https://docs.pytorch.org/docs/stable/index.html
deepcomp | Han et al., Deep Compression (arXiv 1510.00149) | https://arxiv.org/abs/1510.00149
distill | Hinton et al., Distilling the Knowledge (arXiv 1503.02531) | https://arxiv.org/abs/1503.02531
hwnas | Benmeziane et al., Hardware-Aware NAS survey (arXiv 2101.09336) | https://arxiv.org/abs/2101.09336
mcunet | Lin et al., MCUNet (arXiv 2007.10319) | https://arxiv.org/abs/2007.10319
ondevice256 | Lin et al., On-Device Training Under 256KB Memory (arXiv 2206.15472) | https://arxiv.org/abs/2206.15472
horowitz | Horowitz, Computing's energy problem (ISSCC 2014) | https://doi.org/10.1109/ISSCC.2014.6757323
ssp | Ho et al., Stale Synchronous Parallel Parameter Server (NeurIPS 2013) | https://papers.nips.cc/paper_files/paper/2013/hash/b7bb35b9c6ca2aee2df08cf09d7016c2-Abstract.html
gpipe | Huang et al., GPipe (arXiv 1811.06965) | https://arxiv.org/abs/1811.06965
allreduce | Sergeev, Del Balso, Horovod (arXiv 1802.05799) | https://arxiv.org/abs/1802.05799
fedavg | McMahan et al., Federated Averaging (arXiv 1602.05629) | https://arxiv.org/abs/1602.05629
fedprox | Li et al., FedProx (arXiv 1812.06127) | https://arxiv.org/abs/1812.06127
noniid | Zhao et al., Federated Learning with Non-IID Data (arXiv 1806.00582) | https://arxiv.org/abs/1806.00582
serverless | Jonas et al., A Berkeley View on Serverless Computing (arXiv 1902.03383) | https://arxiv.org/abs/1902.03383
yolo | Redmon et al., You Only Look Once (arXiv 1506.02640) | https://arxiv.org/abs/1506.02640
faster_rcnn | Ren et al., Faster R-CNN (arXiv 1506.01497) | https://arxiv.org/abs/1506.01497
unet | Ronneberger et al., U-Net (arXiv 1505.04597) | https://arxiv.org/abs/1505.04597
mask_rcnn | He et al., Mask R-CNN (arXiv 1703.06870) | https://arxiv.org/abs/1703.06870
panoptic | Kirillov et al., Panoptic Segmentation (arXiv 1801.00868) | https://arxiv.org/abs/1801.00868
two_stream | Simonyan, Zisserman, Two-Stream Networks (arXiv 1406.2199) | https://arxiv.org/abs/1406.2199
i3d | Carreira, Zisserman, I3D (arXiv 1705.07750) | https://arxiv.org/abs/1705.07750
slowfast | Feichtenhofer et al., SlowFast (arXiv 1812.03982) | https://arxiv.org/abs/1812.03982
opencv_flow | OpenCV: optical flow | https://docs.opencv.org/4.x/d4/dee/tutorial_optical_flow.html
mediapipe_pose | Google AI Edge: pose landmark detection | https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker
paillier | Paillier, Composite Degree Residuosity Classes (EUROCRYPT 1999) | https://doi.org/10.1007/3-540-48910-X_16
dpsgd | Abadi et al., Deep Learning with Differential Privacy (arXiv 1607.00133) | https://arxiv.org/abs/1607.00133
dp_nist | NIST SP 800-226: evaluating differential privacy guarantees | https://csrc.nist.gov/pubs/sp/800/226/final
shamir | Shamir, How to Share a Secret (1979) | https://doi.org/10.1145/359168.359176
secagg | Bonawitz et al., Practical Secure Aggregation | https://eprint.iacr.org/2017/281
nist_aml | NIST AI 100-2: Adversarial Machine Learning | https://csrc.nist.gov/pubs/ai/100/2/e2025/final
badnets | Gu et al., BadNets (arXiv 1708.06733) | https://arxiv.org/abs/1708.06733
sgx | Intel SGX | https://www.intel.com/content/www/us/en/products/docs/accelerator-engines/software-guard-extensions.html
trustzone_m | TrustZone for Cortex-M | https://www.arm.com/technologies/trustzone-for-cortex-m
swarm | Warnat-Herresthal et al., Swarm Learning (Nature 2021) | https://www.nature.com/articles/s41586-021-03583-3
ciu | jwasham: Coding Interview University (CC BY-SA 4.0) | https://github.com/jwasham/coding-interview-university
ossu | Open Source Society University: Computer Science | https://github.com/ossu/computer-science
algs4 | Sedgewick and Wayne: Algorithms, 4th edition | https://algs4.cs.princeton.edu/home/
mit6006 | MIT 6.006: Introduction to Algorithms | https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/
mit6046 | MIT 6.046J: Design and Analysis of Algorithms | https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/
mit6042 | MIT 6.042J: Mathematics for Computer Science | https://ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-fall-2010/
mit6824 | MIT 6.5840 (formerly 6.824): Distributed Systems | https://pdos.csail.mit.edu/6.824/
mit6858 | MIT 6.858: Computer Systems Security | https://ocw.mit.edu/courses/6-858-computer-systems-security-fall-2014/
mit6851 | MIT 6.851: Advanced Data Structures | https://courses.csail.mit.edu/6.851/
py_complex | Python wiki: Time complexity | https://wiki.python.org/moin/TimeComplexity
py_sort | Python: Sorting techniques | https://docs.python.org/3/howto/sorting.html
py_random | Python: random | https://docs.python.org/3/library/random.html
py_unicode | Python: Unicode HOWTO | https://docs.python.org/3/howto/unicode.html
unicode_std | The Unicode Standard | https://www.unicode.org/versions/latest/
utf8_rfc | RFC 3629: UTF-8 | https://www.rfc-editor.org/rfc/rfc3629
nist_dads | NIST: Dictionary of Algorithms and Data Structures | https://xlinux.nist.gov/dads/
cp_algo | Algorithms for Competitive Programming | https://cp-algorithms.com/
dynamo | DeCandia et al., Dynamo (SOSP 2007) | https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf
py_heapq | Python: heapq | https://docs.python.org/3/library/heapq.html
py_lib | Python: Standard library | https://docs.python.org/3/library/index.html
kernel_rbtree | Linux kernel: Red-black trees | https://docs.kernel.org/core-api/rbtree.html
redis_zset | Redis: Sorted sets | https://redis.io/docs/latest/develop/data-types/sorted-sets/
redis_hll | Redis: HyperLogLog | https://redis.io/docs/latest/develop/data-types/probabilistic/hyperloglogs/
sqlite_format | SQLite: Database file format | https://www.sqlite.org/fileformat2.html
pg_btree | PostgreSQL: B-tree indexes | https://www.postgresql.org/docs/current/btree.html
mmds | Leskovec, Rajaraman, Ullman: Mining of Massive Datasets | http://www.mmds.org/
hll_paper | Flajolet et al., HyperLogLog (2007) | https://algo.inria.fr/flajolet/Publications/FlFuGaMe07.pdf
refguru | Refactoring.Guru: Design patterns | https://refactoring.guru/design-patterns
py_freethread | Python: Support for free threading | https://docs.python.org/3/howto/free-threading-python.html
ostep | Arpaci-Dusseau: Operating Systems, Three Easy Pieces | https://pages.cs.wisc.edu/~remzi/OSTEP/
py_unittest | Python: unittest | https://docs.python.org/3/library/unittest.html
py_mock | Python: unittest.mock | https://docs.python.org/3/library/unittest.mock.html
rfc9110 | RFC 9110: HTTP semantics | https://www.rfc-editor.org/rfc/rfc9110
rfc9113 | RFC 9113: HTTP/2 | https://www.rfc-editor.org/rfc/rfc9113
rfc9114 | RFC 9114: HTTP/3 | https://www.rfc-editor.org/rfc/rfc9114
rfc8446 | RFC 8446: TLS 1.3 | https://www.rfc-editor.org/rfc/rfc8446
rfc9293 | RFC 9293: Transmission Control Protocol | https://www.rfc-editor.org/rfc/rfc9293
crafting | Nystrom: Crafting Interpreters | https://craftinginterpreters.com/
llvm_doc | LLVM: Kaleidoscope tutorial | https://llvm.org/docs/tutorial/
coreutils | GNU Coreutils manual | https://www.gnu.org/software/coreutils/manual/coreutils.html
vim_doc | Vim: user manual | https://vimhelp.org/usr_toc.txt.html
emacs_tour | GNU Emacs: a guided tour | https://www.gnu.org/software/emacs/tour/
strace_doc | strace | https://strace.io/
tcpdump_doc | tcpdump and libpcap | https://www.tcpdump.org/
dora | DORA: software delivery performance metrics | https://dora.dev/guides/dora-metrics-four-keys/
twelve_factor | The Twelve-Factor App | https://12factor.net/
sre_book | Google: Site Reliability Engineering | https://sre.google/sre-book/table-of-contents/
devops_road | roadmap.sh: DevOps | https://roadmap.sh/devops
shannon | Shannon, A Mathematical Theory of Communication (1948) | https://en.wikipedia.org/wiki/A_Mathematical_Theory_of_Communication
rfc1951 | RFC 1951: DEFLATE | https://www.rfc-editor.org/rfc/rfc1951
py_gc | Python: gc | https://docs.python.org/3/library/gc.html
py_gc_internals | CPython: garbage collector design | https://github.com/python/cpython/blob/main/InternalDocs/garbage_collector.md
java_gc | Oracle: HotSpot garbage collection tuning guide | https://docs.oracle.com/en/java/javase/21/gctuning/
saltzer | Saltzer, Schroeder: The Protection of Information in Computer Systems | https://web.mit.edu/Saltzer/www/publications/protection/
owasp_top10 | OWASP Top 10 | https://owasp.org/www-project-top-ten/
capsicum | Capsicum: practical capabilities for UNIX | https://www.cl.cam.ac.uk/research/security/capsicum/
sdp | Martin: The System Design Primer | https://github.com/donnemartin/system-design-primer
latency_num | Latency numbers every programmer should know | https://colin-scott.github.io/personal_website/research/interactive_latency.html
caffeine_doc | Caffeine: cache efficiency | https://github.com/ben-manes/caffeine/wiki/Efficiency
aws_builders | Amazon Builders' Library | https://aws.amazon.com/builders-library/
cap_paper | Gilbert, Lynch: Perspectives on the CAP Theorem | https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer2.pdf
bigtable | Chang et al., Bigtable (OSDI 2006) | https://research.google/pubs/bigtable-a-distributed-storage-system-for-structured-data/
spanner | Corbett et al., Spanner (OSDI 2012) | https://research.google/pubs/spanner-googles-globally-distributed-database-2/
redis_types | Redis documentation | https://redis.io/docs/latest/
pg_doc | PostgreSQL documentation | https://www.postgresql.org/docs/current/
raft_site | Ongaro, Ousterhout: The Raft Consensus Algorithm | https://raft.github.io/
paxos_simple | Lamport: Paxos Made Simple | https://lamport.azurewebsites.net/pubs/paxos-simple.pdf
chubby | Burrows, The Chubby Lock Service (OSDI 2006) | https://research.google/pubs/the-chubby-lock-service-for-loosely-coupled-distributed-systems/
fallacies | Wikipedia: Fallacies of distributed computing | https://en.wikipedia.org/wiki/Fallacies_of_distributed_computing
kafka_doc | Apache Kafka documentation | https://kafka.apache.org/documentation/
rabbit_doc | RabbitMQ tutorials | https://www.rabbitmq.com/tutorials
protobuf_doc | Protocol Buffers: Encoding | https://protobuf.dev/programming-guides/encoding/
grpc_doc | gRPC documentation | https://grpc.io/docs/
celery_doc | Celery documentation | https://docs.celeryq.dev/en/stable/
zmq_guide | ZeroMQ: The Guide | https://zguide.zeromq.org/
msgpack | MessagePack | https://msgpack.org/
avro | Apache Avro documentation | https://avro.apache.org/docs/
thrift_doc | Apache Thrift | https://thrift.apache.org/
activemq | Apache ActiveMQ | https://activemq.apache.org/
sqs_doc | Amazon SQS developer guide | https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/welcome.html
sns_doc | Amazon SNS developer guide | https://docs.aws.amazon.com/sns/latest/dg/welcome.html
uuid_rfc | RFC 9562: UUIDs | https://www.rfc-editor.org/rfc/rfc9562
gfs | Ghemawat et al., The Google File System (SOSP 2003) | https://research.google/pubs/the-google-file-system/
mapreduce | Dean, Ghemawat, MapReduce (OSDI 2004) | https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/
asan | Serebryany et al., AddressSanitizer (USENIX ATC 2012) | https://research.google/pubs/addresssanitizer-a-fast-address-sanity-checker/
csp_paper | Hoare: Communicating Sequential Processes | https://www.cs.cmu.edu/~crary/819-f09/Hoare78.pdf
drepper | Drepper: What Every Programmer Should Know About Memory | https://people.freebsd.org/~lstewart/articles/cpumemory.pdf
pipelines | Dennison, Continuous Pipelines at Google (2015) | https://research.google/pubs/continuous-pipelines-at-google/
photon | Gupta, Shute, High-Availability at Massive Scale (2015) | https://research.google/pubs/high-availability-at-massive-scale-building-googles-data-infrastructure-for-ads/
codesearch | Sadowski et al., How Developers Search for Code (2015) | https://research.google/pubs/how-developers-search-for-code-a-case-study/
dunlosky | Dunlosky et al., Improving Students' Learning With Effective Learning Techniques (2013) | https://pubmed.ncbi.nlm.nih.gov/26173288/
anki | Anki manual: Background | https://docs.ankiweb.net/background.html
sdp_leet | LeetCode: problem set | https://leetcode.com/problemset/
hired_canvas | HiredInTech: The algorithm design canvas | https://www.hiredintech.com/courses/algorithm-design
techhandbook | Tech Interview Handbook | https://www.techinterviewhandbook.org/
aapcs | Arm: Procedure Call Standard for the Arm Architecture | https://github.com/ARM-software/abi-aa/blob/main/aapcs32/aapcs32.rst
allegro_acs | Allegro MicroSystems: ACS712 current sensor | https://www.allegromicro.com/en/products/sense/current-sensor-ics/zero-to-fifty-amp-integrated-conductor-sensor-ics/acs712
arm_barrier | Arm AN321: Cortex-M memory barrier instructions | https://developer.arm.com/documentation/dai0321/latest/
arm_cmsis | Arm: CMSIS documentation | https://arm-software.github.io/CMSIS_6/latest/General/index.html
arm_cortexm | Arm: Cortex-M3 Devices Generic User Guide | https://developer.arm.com/documentation/dui0552/latest/
arm_dsp | Arm: CMSIS-DSP library | https://arm-software.github.io/CMSIS-DSP/latest/
arm_glossary | Arm: What are embedded systems? | https://www.arm.com/glossary/embedded-systems
arm_m4 | Arm: Cortex-M4 Devices Generic User Guide | https://developer.arm.com/documentation/dui0553/latest/
arm_nvic | Arm: CMSIS interrupts and exceptions (NVIC) | https://arm-software.github.io/CMSIS_6/latest/Core/group__NVIC__gr.html
arm_semihost | Arm: Semihosting for AArch32 and AArch64 | https://github.com/ARM-software/abi-aa/blob/main/semihosting/semihosting.rst
at24c512 | Microchip: AT24C512C I2C EEPROM | https://www.microchip.com/en-us/product/AT24C512C
at89s52 | Microchip: AT89S52 microcontroller | https://www.microchip.com/en-us/product/AT89S52
atmega32 | Microchip: ATmega32A microcontroller | https://www.microchip.com/en-us/product/ATmega32A
autosar_cp | AUTOSAR: Standards | https://www.autosar.org
aws_iot | AWS: AWS IoT Core developer guide | https://docs.aws.amazon.com/iot/latest/developerguide/what-is-aws-iot.html
barr_volatile | Barr Group: How to use C's volatile keyword | https://barrgroup.com/blog/how-use-cs-volatile-keyword
bosch_can | CSS Electronics: CAN bus explained | https://www.csselectronics.com/pages/can-bus-simple-intro-tutorial
c_int | cppreference: Fixed width integer types in C | https://en.cppreference.com/w/c/types/integer
c_ref | cppreference: C language reference | https://en.cppreference.com/w/c
cert_exp | SEI CERT C: Expressions | https://wiki.sei.cmu.edu/confluence/display/c/Rule+03.+Expressions+%28EXP%29
cert_goto | SEI CERT C: MEM12-C, goto chain on error | https://wiki.sei.cmu.edu/confluence/display/c/MEM12-C.+Consider+using+a+goto+chain+when+leaving+a+function+on+error+when+using+and+releasing+resources
cert_int | SEI CERT C: Integers | https://wiki.sei.cmu.edu/confluence/display/c/Rule+04.+Integers+%28INT%29
cert_mem | SEI CERT C: Memory management | https://wiki.sei.cmu.edu/confluence/display/c/Rule+08.+Memory+Management+%28MEM%29
cert_pre | SEI CERT C: Preprocessor | https://wiki.sei.cmu.edu/confluence/display/c/Rule+01.+Preprocessor+%28PRE%29
cmake_tc | CMake: cmake-toolchains manual | https://cmake.org/cmake/help/latest/manual/cmake-toolchains.7.html
cmake_tut | CMake: Official tutorial | https://cmake.org/cmake/help/latest/guide/tutorial/index.html
cpp_core | ISO C++: C++ Core Guidelines | https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines
cpp_ref | cppreference: C++ language reference | https://en.cppreference.com/w/cpp
cs_f401 | ST: STM32F401RE product page and manuals | https://www.st.com/en/microcontrollers-microprocessors/stm32f401re.html
cs_st_rm | ST: STM32F103 product page and reference manual | https://www.st.com/en/microcontrollers-microprocessors/stm32f103.html
dht11 | Adafruit: DHT11 and DHT22 sensors | https://learn.adafruit.com/dht
ds18b20 | Analog Devices: DS18B20 thermometer | https://www.analog.com/en/products/ds18b20.html
emb_repo | TheEmbeDEADInterview question collection | https://github.com/imsunilvaghela/TheEmbeDEADInterview
embedded_cpp | ISO/IEC TR 18015: C++ performance | https://www.open-std.org/jtc1/sc22/wg21/docs/TR18015.pdf
esp32_smp | Espressif: FreeRTOS SMP in ESP-IDF | https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/system/freertos_idf.html
esp_mqtt | Espressif: ESP-MQTT | https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/protocols/mqtt.html
freertos_doc | FreeRTOS: Kernel documentation | https://www.freertos.org/Documentation/00-Overview
freertos_list | FreeRTOS kernel source: list.c | https://github.com/FreeRTOS/FreeRTOS-Kernel/blob/main/list.c
freertos_stack | FreeRTOS: Stack usage and overflow checking | https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/09-Memory-management/02-Stack-usage-and-stack-overflow-checking
freertos_stream | FreeRTOS: Stream and message buffers | https://www.freertos.org/Documentation/02-Kernel/02-Kernel-features/04-Stream-and-message-buffers/01-RTOS-stream-and-message-buffers
gcc_asm | GCC: Inline assembly | https://gcc.gnu.org/onlinedocs/gcc/Using-Assembly-Language-with-C.html
gcc_attr | GCC: Attribute syntax and type attributes | https://gcc.gnu.org/onlinedocs/gcc/Common-Type-Attributes.html
gcc_dialect | GCC: Options controlling the C dialect | https://gcc.gnu.org/onlinedocs/gcc/C-Dialect-Options.html
gcc_inline | GCC: An inline function is as fast as a macro | https://gcc.gnu.org/onlinedocs/gcc/Inline.html
gcc_opt | GCC: Options that control optimization | https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html
gcov | GCC: gcov, a test coverage program | https://gcc.gnu.org/onlinedocs/gcc/Gcov.html
gdb_doc | GNU: Debugging with GDB | https://sourceware.org/gdb/current/onlinedocs/gdb.html/
gnu_binutils | GNU: Binutils documentation | https://sourceware.org/binutils/docs/binutils/
gnu_cpp | GNU: The C preprocessor | https://gcc.gnu.org/onlinedocs/cpp/
gnu_ld | GNU: Linker scripts | https://sourceware.org/binutils/docs/ld/Scripts.html
gnu_make | GNU: Make manual | https://www.gnu.org/software/make/manual/make.html
gnu_size | GNU: size | https://sourceware.org/binutils/docs/binutils/size.html
godbolt | Compiler Explorer | https://godbolt.org/
hacker_delight | Stanford: Bit twiddling hacks | https://graphics.stanford.edu/~seander/bithacks.html
hcsr04 | SparkFun: HC-SR04 ultrasonic sensor | https://www.sparkfun.com/ultrasonic-distance-sensor-hc-sr04.html
hd44780 | Hitachi HD44780U datasheet (SparkFun copy) | https://cdn.sparkfun.com/assets/9/5/f/7/b/HD44780.pdf
hocwiki_schem | SparkFun: How to read a schematic | https://learn.sparkfun.com/tutorials/how-to-read-a-schematic/all
iec_fs | IEC: Functional safety | https://www.iec.ch/functional-safety
infineon_mos | Texas Instruments: Fundamentals of MOSFET and IGBT gate driver circuits | https://www.ti.com/lit/pdf/slua618
intel_hex | Wikipedia: Intel HEX | https://en.wikipedia.org/wiki/Intel_HEX
iso_26262 | ISO 26262-1: Road vehicles, functional safety | https://www.iso.org/standard/68383.html
ltspice | Analog Devices: LTspice | https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html
madgwick | x-io: Fusion, IMU and AHRS library | https://github.com/xioTechnologies/Fusion
mars_pathfinder | Mike Jones: What really happened on Mars | https://www.cs.cornell.edu/courses/cs614/1999sp/papers/pathfinder.html
mcp4725 | Microchip: MCP4725 DAC | https://www.microchip.com/en-us/product/MCP4725
mcs51 | Microchip: 8051 instruction set manual | https://ww1.microchip.com/downloads/en/DeviceDoc/doc0509.pdf
mcu_st | ST: STM32 microcontrollers | https://www.st.com/en/microcontrollers-microprocessors/stm32-32-bit-arm-cortex-mcus.html
memfault_hf | Memfault Interrupt: Debugging a HardFault on Cortex-M | https://interrupt.memfault.com/blog/cortex-m-hardfault-debug
misra | MISRA | https://misra.org.uk/
mpu6050 | Adafruit: MPU-6050 | https://learn.adafruit.com/mpu6050-6-dof-accelerometer-and-gyro
mpy_esp32 | MicroPython: Quick reference for the ESP32 | https://docs.micropython.org/en/latest/esp32/quickref.html
mpy_net | MicroPython: network module | https://docs.micropython.org/en/latest/library/network.html
mpy_rp2 | MicroPython: Quick reference for the RP2 | https://docs.micropython.org/en/latest/rp2/quickref.html
mqtt_spec | OASIS: MQTT 5.0 | https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html
nasa_mcdc | NASA: A practical tutorial on MC/DC | https://ntrs.nasa.gov/citations/20010057789
nist_iot | NIST: Cybersecurity for IoT program | https://www.nist.gov/itl/applied-cybersecurity/nist-cybersecurity-iot-program
nxp_i2c | I2C-bus.org: I2C specification overview | https://www.i2c-bus.org/specification/
onsemi_rect | onsemi: Rectifier applications handbook | https://www.onsemi.com/pub/collateral/hb214-d.pdf
openocd | OpenOCD: User's guide | https://openocd.org/doc/html/index.html
pir_murata | Adafruit: PIR motion sensor | https://learn.adafruit.com/pir-passive-infrared-proximity-motion-sensor
proteus | Labcenter: Proteus VSM | https://www.labcenter.com/simulation/
py_intro | Python tutorial: An informal introduction | https://docs.python.org/3/tutorial/introduction.html
py_interp | Python tutorial: Using the interpreter | https://docs.python.org/3/tutorial/interpreter.html
py_flow | Python tutorial: Control flow and functions | https://docs.python.org/3/tutorial/controlflow.html
py_ds | Python tutorial: Data structures | https://docs.python.org/3/tutorial/datastructures.html
py_errors | Python tutorial: Errors and exceptions | https://docs.python.org/3/tutorial/errors.html
py_io | Python tutorial: Input and output | https://docs.python.org/3/tutorial/inputoutput.html
py_modules | Python tutorial: Modules | https://docs.python.org/3/tutorial/modules.html
py_float | Python tutorial: Floating-point arithmetic | https://docs.python.org/3/tutorial/floatingpoint.html
py_classes | Python tutorial: Classes | https://docs.python.org/3/tutorial/classes.html
py_types | Python: Built-in types | https://docs.python.org/3/library/stdtypes.html
py_str | Python: Text and string methods | https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str
py_faq | Python: Programming FAQ | https://docs.python.org/3/faq/programming.html
py_venv | Python tutorial: Virtual environments and packages | https://docs.python.org/3/tutorial/venv.html
py_pdb | Python: pdb, the debugger | https://docs.python.org/3/library/pdb.html
py_whatsnew315 | Python: What's new in 3.15 | https://docs.python.org/3/whatsnew/3.15.html
py_dl | Python: Downloads | https://www.python.org/downloads/
pep8 | PEP 8: Style guide for Python code | https://peps.python.org/pep-0008/
pypa | PyPA: Installing packages | https://packaging.python.org/en/latest/tutorials/installing-packages/
c_main | cppreference: The main function in C | https://en.cppreference.com/w/c/language/main_function
py_doc | Python: The Python tutorial | https://docs.python.org/3/tutorial/
pyserial_doc | pySerial documentation | https://pyserial.readthedocs.io/en/latest/
renode_doc | Renode documentation | https://renode.readthedocs.io/en/latest/
rfc_osi | RFC 1122: Requirements for Internet hosts | https://www.rfc-editor.org/rfc/rfc1122
rp2040 | Raspberry Pi: Pico-series microcontrollers | https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html
samek_fsm | Quantum Leaps: State machines | https://www.state-machine.com/fsm
sbprojects_ir | SB-Projects: NEC infrared protocol | https://www.sbprojects.net/knowledge/ir/nec.php
sht4x | Sensirion: SHT40 | https://sensirion.com/products/catalog/SHT40
si7020 | Silicon Labs: Si7020-A20 | https://www.silabs.com/sensors/humidity/si7006-13-20-21-34/device.si7020-a20-gm
srec | Wikipedia: SREC file format | https://en.wikipedia.org/wiki/SREC_(file_format)
st_adc_an | ST AN2834: ADC accuracy in STM32 | https://www.st.com/resource/en/application_note/an2834-how-to-optimize-the-adc-accuracy-in-the-stm32-mcus-stmicroelectronics.pdf
st_boot | ST AN2606: STM32 system memory boot mode | https://www.st.com/resource/en/application_note/an2606-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf
st_cubeide | ST: STM32CubeIDE | https://www.st.com/en/development-tools/stm32cubeide.html
st_dma | ST AN4031: Using the STM32F2, F4 and F7 DMA controller | https://www.st.com/resource/en/application_note/an4031-using-the-stm32f2-stm32f4-and-stm32f7-series-dma-controller-stmicroelectronics.pdf
st_encoder | ST AN4013: Introduction to timers for STM32 | https://www.st.com/resource/en/application_note/an4013-introduction-to-timers-for-stm32-mcus-stmicroelectronics.pdf
st_mpu | ST AN4838: Managing memory protection unit in STM32 | https://www.st.com/resource/en/application_note/an4838-introduction-to-memory-protection-unit-management-on-stm32-mcus-stmicroelectronics.pdf
st_pwm | ST AN4776: General-purpose timer cookbook | https://www.st.com/resource/en/application_note/an4776-generalpurpose-timer-cookbook-for-stm32-microcontrollers-stmicroelectronics.pdf
st_spi | Analog Devices: Introduction to SPI interface | https://www.analog.com/en/resources/analog-dialogue/articles/introduction-to-spi-interface.html
st_triac | ST AN439: Snubberless and logic level triac behaviour at turn-off | https://www.st.com/resource/en/application_note/an439-snubberless-and-logic-level-triac-behavior-at-turnoff-stmicroelectronics.pdf
tcrt5000 | Vishay: TCRT5000 | https://www.vishay.com/en/product/83760/
ti_can | TI SLOA101: Introduction to the Controller Area Network | https://www.ti.com/lit/pdf/sloa101
ti_drv | TI: DRV8871 motor driver | https://www.ti.com/product/DRV8871
ti_filter | Steven W. Smith: Moving average filters (DSP Guide) | https://www.dspguide.com/ch15.htm
ti_flyback | TI: Inductive load protection and flyback, ULN2003A | https://www.ti.com/lit/pdf/slrs027
ti_flyback_psu | TI SNVA761A: How to design a flyback converter | https://www.ti.com/lit/pdf/snva761
ti_iec | KiCad: Schematic editor manual | https://docs.kicad.org/master/en/eeschema/eeschema.html
ti_l298 | ST: L298 dual full-bridge driver | https://www.st.com/en/motor-drivers/l298.html
ti_lm35 | TI: LM35 temperature sensor | https://www.ti.com/product/LM35
ti_lm78 | TI: UA78 (7805) linear regulators | https://www.ti.com/product/UA78
ti_ntc | TI: Temperature sensing with thermistors | https://www.ti.com/lit/pdf/slua398
ti_rs485 | TI SLLA070: RS-422 and RS-485 standards overview | https://www.ti.com/lit/pdf/slla070
ti_shunt | TI: INA219 current monitor | https://www.ti.com/product/INA219
ti_uart | TI SPRUGP1: UART user guide | https://www.ti.com/lit/pdf/sprugp1
ti_uln | TI: ULN2003A Darlington array | https://www.ti.com/product/ULN2003A
tsop48 | Vishay: TSOP48 infrared receiver modules | https://www.vishay.com/en/product/82459/
umldi | OMG: Unified Modeling Language 2.5.1 | https://www.omg.org/spec/UML/2.5.1/About-UML
unity_doc | ThrowTheSwitch: Unity test framework | https://www.throwtheswitch.org/unity
vishay_ir | Vishay: TSAL6200 infrared LED | https://www.vishay.com/en/product/81010/
vishay_led | Vishay: TLHR5400 LED | https://www.vishay.com/en/product/83009/
vishay_moc | onsemi: MOC3041M triac driver | https://www.onsemi.com/products/optocouplers/random-phase-zero-cross-triac-drivers/moc3041m
vishay_ntc | Vishay: NTC thermistors | https://www.vishay.com/en/thermistors/ntc/
w25q | Winbond: Serial NOR flash | https://www.winbond.com/hq/product/code-storage-flash-memory/serial-nor-flash/
zephyr_doc | Zephyr Project documentation | https://docs.zephyrproject.org/latest/kernel/services/index.html
rust_book | The Rust Programming Language | https://doc.rust-lang.org/book/
rust_ref | The Rust Reference | https://doc.rust-lang.org/reference/
rust_std | The Rust Standard Library | https://doc.rust-lang.org/std/
rust_edition | The Rust Edition Guide | https://doc.rust-lang.org/edition-guide/
rust_example | Rust by Example | https://doc.rust-lang.org/rust-by-example/
rust_nomicon | The Rustonomicon | https://doc.rust-lang.org/nomicon/
rust_platform | The rustc book: Platform support | https://doc.rust-lang.org/rustc/platform-support.html
rust_async | Asynchronous Programming in Rust | https://rust-lang.github.io/async-book/
rust_api | Rust API Guidelines | https://rust-lang.github.io/api-guidelines/
rust_atomics | Mara Bos: Rust Atomics and Locks | https://mara.nl/atomics/
cargo_book | The Cargo Book | https://doc.rust-lang.org/cargo/
clippy | Clippy documentation | https://doc.rust-lang.org/clippy/
rust_embedded | The Embedded Rust Book | https://docs.rust-embedded.org/book/
rust_embedded_c | The Embedded Rust Book: A little Rust with your C | https://docs.rust-embedded.org/book/interoperability/rust-with-c.html
cortex_m_rt | cortex-m-rt documentation | https://docs.rs/cortex-m-rt/latest/cortex_m_rt/
svd2rust | svd2rust documentation | https://docs.rs/svd2rust/latest/svd2rust/
embedded_hal | embedded-hal documentation | https://docs.rs/embedded-hal/latest/embedded_hal/
stm32f1_hal | stm32f1xx-hal documentation | https://docs.rs/stm32f1xx-hal/latest/stm32f1xx_hal/
critical_section | critical-section documentation | https://docs.rs/critical-section/latest/critical_section/
rtic_book | Real-Time Interrupt-driven Concurrency (RTIC) book | https://rtic.rs/2/book/en/
embassy_book | Embassy Book | https://embassy.dev/book/
embassy_docs | Embassy API documentation | https://docs.embassy.dev/
esp_rust | The Rust on ESP Book | https://docs.espressif.com/projects/rust/book/
esp_hal | Espressif: esp-hal documentation | https://docs.espressif.com/projects/rust/esp-hal/latest/
probe_rs | probe-rs documentation | https://probe.rs/docs/
defmt_book | defmt book | https://defmt.ferrous-systems.com/
bindgen | The bindgen User Guide | https://rust-lang.github.io/rust-bindgen/
gpt3 | Brown et al., Language Models are Few-Shot Learners (arXiv 2005.14165) | https://arxiv.org/abs/2005.14165
llm_course | Hugging Face: LLM Course | https://huggingface.co/learn/llm-course
vllm_doc | vLLM documentation | https://docs.vllm.ai/en/latest/
rope | Su et al., RoFormer: Rotary Position Embedding (arXiv 2104.09864) | https://arxiv.org/abs/2104.09864
gqa | Ainslie et al., GQA (arXiv 2305.13245) | https://arxiv.org/abs/2305.13245
rmsnorm | Zhang, Sennrich, Root Mean Square Layer Normalization (arXiv 1910.07467) | https://arxiv.org/abs/1910.07467
glu | Shazeer, GLU Variants Improve Transformer (arXiv 2002.05202) | https://arxiv.org/abs/2002.05202
flash_attn | Dao et al., FlashAttention (arXiv 2205.14135) | https://arxiv.org/abs/2205.14135
bpe | Sennrich et al., Neural Machine Translation of Rare Words with Subword Units (arXiv 1508.07909) | https://arxiv.org/abs/1508.07909
sentencepiece | Kudo, Richardson, SentencePiece (arXiv 1808.06226) | https://arxiv.org/abs/1808.06226
hf_tokenizer | Hugging Face: Tokenization algorithms | https://huggingface.co/docs/transformers/tokenizer_summary
sbert | Sentence Transformers documentation | https://www.sbert.net/
lost_middle | Liu et al., Lost in the Middle (TACL 2024) | https://aclanthology.org/2024.tacl-1.9/
longformer | Beltagy et al., Longformer (arXiv 2004.05150) | https://arxiv.org/abs/2004.05150
attention_sinks | Xiao et al., Efficient Streaming Language Models with Attention Sinks (arXiv 2309.17453) | https://arxiv.org/abs/2309.17453
context_eng | Anthropic: Effective context engineering for AI agents | https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
contextual_ret | Anthropic: Introducing Contextual Retrieval | https://www.anthropic.com/news/contextual-retrieval
claude_caching | Claude Docs: Prompt caching | https://platform.claude.com/docs/en/build-with-claude/prompt-caching
memgpt | Packer et al., MemGPT (arXiv 2310.08560) | https://arxiv.org/abs/2310.08560
anthropic_prompt | Claude Docs: Prompting best practices | https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
evals_agents | Anthropic: Demystifying evals for AI agents | https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
claude_structured | Claude Docs: Structured outputs | https://platform.claude.com/docs/en/build-with-claude/structured-outputs
openai_structured | OpenAI: Structured model outputs | https://developers.openai.com/api/docs/guides/structured-outputs
json_schema | Understanding JSON Schema | https://json-schema.org/understanding-json-schema/
guided_gen | Willard, Louf, Efficient Guided Generation for Large Language Models (arXiv 2307.09702) | https://arxiv.org/abs/2307.09702
vllm_structured | vLLM: Structured outputs | https://docs.vllm.ai/en/latest/features/structured_outputs/
cot | Wei et al., Chain-of-Thought Prompting (arXiv 2201.11903) | https://arxiv.org/abs/2201.11903
self_consistency | Wang et al., Self-Consistency (arXiv 2203.11171) | https://arxiv.org/abs/2203.11171
test_time | Snell et al., Scaling LLM Test-Time Compute Optimally (arXiv 2408.03314) | https://arxiv.org/abs/2408.03314
prm | Lightman et al., Let's Verify Step by Step (arXiv 2305.20050) | https://arxiv.org/abs/2305.20050
deepseek_r1 | DeepSeek-AI, DeepSeek-R1 (arXiv 2501.12948) | https://arxiv.org/abs/2501.12948
rag_paper | Lewis et al., Retrieval-Augmented Generation (arXiv 2005.11401) | https://arxiv.org/abs/2005.11401
ragas_paper | Es et al., Ragas (arXiv 2309.15217) | https://arxiv.org/abs/2309.15217
hyde_paper | Gao et al., Precise Zero-Shot Dense Retrieval without Relevance Labels, HyDE (arXiv 2212.10496) | https://arxiv.org/abs/2212.10496
raptor | Sarthi et al., RAPTOR (arXiv 2401.18059) | https://arxiv.org/abs/2401.18059
self_rag | Asai et al., Self-RAG (arXiv 2310.11511) | https://arxiv.org/abs/2310.11511
adaptive_rag | Jeong et al., Adaptive-RAG (arXiv 2403.14403) | https://arxiv.org/abs/2403.14403
hnsw_paper | Malkov, Yashunin, Hierarchical Navigable Small World graphs (arXiv 1603.09320) | https://arxiv.org/abs/1603.09320
faiss_wiki | Faiss wiki: Guidelines to choose an index | https://github.com/facebookresearch/faiss/wiki/Guidelines-to-choose-an-index
pgvector | pgvector documentation | https://github.com/pgvector/pgvector
bm25_doc | Elasticsearch: Similarity settings (BM25) | https://www.elastic.co/docs/reference/elasticsearch/index-settings/similarity
rrf_paper | Cormack et al., Reciprocal Rank Fusion (SIGIR 2009) | https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf
sbert_rerank | Sentence Transformers: Retrieve and re-rank | https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html
claude_tools | Claude Docs: Tool use | https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
agents_guide | Anthropic: Building effective agents | https://www.anthropic.com/engineering/building-effective-agents
aws_backoff | AWS: Timeouts, retries, and backoff with jitter | https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/
mcp_spec | Model Context Protocol specification | https://modelcontextprotocol.io/specification/latest
mcp_arch | Model Context Protocol: Architecture overview | https://modelcontextprotocol.io/docs/learn/architecture
mcp_changes | Model Context Protocol: Key changes | https://modelcontextprotocol.io/specification/latest/changelog
mcp_security | Model Context Protocol: Security best practices | https://modelcontextprotocol.io/specification/latest/basic/security_best_practices
react_paper | Yao et al., ReAct (arXiv 2210.03629) | https://arxiv.org/abs/2210.03629
plan_solve | Wang et al., Plan-and-Solve Prompting (arXiv 2305.04091) | https://arxiv.org/abs/2305.04091
reflexion | Shinn et al., Reflexion (arXiv 2303.11366) | https://arxiv.org/abs/2303.11366
generative_agents | Park et al., Generative Agents (arXiv 2304.03442) | https://arxiv.org/abs/2304.03442
multi_agent | Anthropic: How we built our multi-agent research system | https://www.anthropic.com/engineering/multi-agent-research-system
swe_agent | Yang et al., SWE-agent (arXiv 2405.15793) | https://arxiv.org/abs/2405.15793
swe_bench | Jimenez et al., SWE-bench (arXiv 2310.06770) | https://arxiv.org/abs/2310.06770
osworld | Xie et al., OSWorld (arXiv 2404.07972) | https://arxiv.org/abs/2404.07972
lora_paper | Hu et al., LoRA (arXiv 2106.09685) | https://arxiv.org/abs/2106.09685
qlora_paper | Dettmers et al., QLoRA (arXiv 2305.14314) | https://arxiv.org/abs/2305.14314
hf_peft | Hugging Face: PEFT documentation | https://huggingface.co/docs/peft/index
hf_trl | Hugging Face: TRL documentation | https://huggingface.co/docs/trl/index
instructgpt | Ouyang et al., Training language models to follow instructions with human feedback (arXiv 2203.02155) | https://arxiv.org/abs/2203.02155
dpo_paper | Rafailov et al., Direct Preference Optimization (arXiv 2305.18290) | https://arxiv.org/abs/2305.18290
grpo_paper | Shao et al., DeepSeekMath, GRPO (arXiv 2402.03300) | https://arxiv.org/abs/2402.03300
reward_overopt | Gao et al., Scaling Laws for Reward Model Overoptimization (arXiv 2210.10760) | https://arxiv.org/abs/2210.10760
distill_paper | Hinton et al., Distilling the Knowledge in a Neural Network (arXiv 1503.02531) | https://arxiv.org/abs/1503.02531
self_instruct | Wang et al., Self-Instruct (arXiv 2212.10560) | https://arxiv.org/abs/2212.10560
switch_paper | Fedus et al., Switch Transformers (arXiv 2101.03961) | https://arxiv.org/abs/2101.03961
mixtral_paper | Jiang et al., Mixtral of Experts (arXiv 2401.04088) | https://arxiv.org/abs/2401.04088
deepseek_v3 | DeepSeek-AI, DeepSeek-V3 Technical Report (arXiv 2412.19437) | https://arxiv.org/abs/2412.19437
gptq_paper | Frantar et al., GPTQ (arXiv 2210.17323) | https://arxiv.org/abs/2210.17323
awq_paper | Lin et al., AWQ (arXiv 2306.00978) | https://arxiv.org/abs/2306.00978
fp8_paper | Micikevicius et al., FP8 Formats for Deep Learning (arXiv 2209.05433) | https://arxiv.org/abs/2209.05433
kbit_scaling | Dettmers, Zettlemoyer, The case for 4-bit precision (arXiv 2212.09720) | https://arxiv.org/abs/2212.09720
vllm_quant | vLLM: Quantization | https://docs.vllm.ai/en/latest/features/quantization/
pagedattn | Kwon et al., Efficient Memory Management for LLM Serving with PagedAttention (arXiv 2309.06180) | https://arxiv.org/abs/2309.06180
spec_decode | Leviathan et al., Fast Inference from Transformers via Speculative Decoding (arXiv 2211.17192) | https://arxiv.org/abs/2211.17192
sglang_paper | Zheng et al., SGLang (arXiv 2312.07104) | https://arxiv.org/abs/2312.07104
vllm_prefix | vLLM: Automatic prefix caching | https://docs.vllm.ai/en/latest/design/prefix_caching.html
sglang_doc | SGLang documentation | https://docs.sglang.io/
clip_paper | Radford et al., CLIP (arXiv 2103.00020) | https://arxiv.org/abs/2103.00020
llava_paper | Liu et al., Visual Instruction Tuning, LLaVA (arXiv 2304.08485) | https://arxiv.org/abs/2304.08485
moshi_paper | Defossez et al., Moshi (arXiv 2410.00037) | https://arxiv.org/abs/2410.00037
llm_judge | Zheng et al., Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena (arXiv 2306.05685) | https://arxiv.org/abs/2306.05685
claude_citations | Claude Docs: Citations | https://platform.claude.com/docs/en/build-with-claude/citations
owasp_llm | OWASP Top 10 for LLM Applications | https://genai.owasp.org/llm-top-10/
owasp_agentic | OWASP Top 10 for Agentic Applications 2026 | https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
indirect_injection | Greshake et al., Indirect Prompt Injection (arXiv 2302.12173) | https://arxiv.org/abs/2302.12173
camel_paper | Debenedetti et al., Defeating Prompt Injections by Design, CaMeL (arXiv 2503.18813) | https://arxiv.org/abs/2503.18813
lethal_trifecta | Simon Willison: The lethal trifecta for AI agents | https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/
otel_genai | OpenTelemetry: Semantic conventions for generative AI | https://github.com/open-telemetry/semantic-conventions-genai
openai_caching | OpenAI: Prompt caching | https://developers.openai.com/api/docs/guides/prompt-caching
prompt_report | Schulhoff et al., The Prompt Report (arXiv 2406.06608) | https://arxiv.org/abs/2406.06608
openai_prompt | OpenAI: Prompt engineering | https://developers.openai.com/api/docs/guides/prompt-engineering
openai_latest | OpenAI: Using the latest model | https://developers.openai.com/api/docs/guides/latest-model
openai_reasoning | OpenAI: Reasoning models | https://developers.openai.com/api/docs/guides/reasoning
gemini_prompt | Google AI: Prompt design strategies | https://aistudio.google.com/docs/prompting-strategies
format_sensitivity | Sclar et al., Sensitivity to spurious features in prompt design (arXiv 2310.11324) | https://arxiv.org/abs/2310.11324
dspy_docs | DSPy documentation | https://dspy.ai/current/
dspy_paper | Khattab et al., DSPy (arXiv 2310.03714) | https://arxiv.org/abs/2310.03714
gepa_paper | Agrawal et al., GEPA: Reflective prompt evolution (arXiv 2507.19457) | https://arxiv.org/abs/2507.19457
ace_paper | Zhang et al., Agentic Context Engineering (arXiv 2510.04618) | https://arxiv.org/abs/2510.04618
codex_best | OpenAI Codex: Best practices | https://learn.chatgpt.com/guides/best-practices
codex_agents | OpenAI Codex: Custom instructions with AGENTS.md | https://learn.chatgpt.com/docs/agent-configuration/agents-md
claude_code_best | Claude Code: Best practices | https://code.claude.com/docs/en/best-practices
claude_code_memory | Claude Code: Memory and CLAUDE.md | https://code.claude.com/docs/en/memory
copilot_prompt | GitHub Docs: Prompt engineering for Copilot | https://docs.github.com/en/copilot/concepts/prompting-and-context/prompt-engineering
agents_md | AGENTS.md: an open format for coding agents | https://agents.md/
spec_kit | GitHub Spec Kit | https://github.com/github/spec-kit
pkg_hallucination | Spracklen et al., Package hallucinations in code LLMs (arXiv 2406.10279) | https://arxiv.org/abs/2406.10279
copilot_vuln | Pearce et al., Asleep at the Keyboard? (arXiv 2108.09293) | https://arxiv.org/abs/2108.09293
verilog_eval2 | Pinckney et al., Revisiting VerilogEval (arXiv 2408.11053) | https://arxiv.org/abs/2408.11053
cvdp_paper | Pinckney et al., CVDP benchmark (arXiv 2506.14074) | https://arxiv.org/abs/2506.14074
agentic_verilog | Yubeaton et al., Exploring the agentic frontier of Verilog (arXiv 2603.19347) | https://arxiv.org/abs/2603.19347
chipverilog_paper | Tan et al., ChipVerilog (arXiv 2607.13079) | https://arxiv.org/abs/2607.13079
chipchat_paper | Blocklove et al., Chip-Chat (arXiv 2305.13243) | https://arxiv.org/abs/2305.13243
chateda_paper | Wu et al., ChatEDA (arXiv 2308.10204) | https://arxiv.org/abs/2308.10204
autobench_paper | Qiu et al., AutoBench (arXiv 2407.03891) | https://arxiv.org/abs/2407.03891
correctbench_paper | Qiu et al., CorrectBench (arXiv 2411.08510) | https://arxiv.org/abs/2411.08510
assertllm_paper | Fang et al., AssertLLM (arXiv 2402.00386) | https://arxiv.org/abs/2402.00386
assertllm2_paper | Wu et al., AssertLLM2 benchmark (arXiv 2605.27472) | https://arxiv.org/abs/2605.27472
uvmarvel_paper | Ye et al., UVMarvel (arXiv 2605.04704) | https://arxiv.org/abs/2605.04704
dvbench_paper | Qian et al., DVBench (arXiv 2611.25066) | https://arxiv.org/abs/2611.25066
llm_eda_survey | Zheng et al., A Survey on LLM-Integrated Hardware Design Verification (arXiv 2610.10580) | https://arxiv.org/abs/2610.10580
eda_handoff_survey | Liu et al., Agentic EDA: A Handoff Perspective (arXiv 2606.19795) | https://arxiv.org/abs/2606.19795
analogcoder_paper | Lai et al., AnalogCoder (arXiv 2405.14918) | https://arxiv.org/abs/2405.14918
analogcoder_pro | Lai et al., AnalogCoder-Pro (arXiv 2508.02518) | https://arxiv.org/abs/2508.02518
lowrisc_style | lowRISC Verilog coding style guide | https://github.com/lowRISC/style-guides/blob/master/VerilogCodingStyle.md
ieee1800 | IEEE 1800-2023, SystemVerilog standard | https://ieeexplore.ieee.org/document/10458102
verilator_warn | Verilator: Errors and warnings | https://verilator.org/guide/latest/warnings.html
sby_docs | SymbiYosys (SBY) documentation | https://yosyshq.readthedocs.io/projects/sby/en/latest/
cocotb_docs | cocotb documentation | https://docs.cocotb.org/en/stable/
opensta_docs | OpenSTA static timing verifier | https://github.com/The-OpenROAD-Project/OpenSTA
openroad_docs | OpenROAD documentation | https://openroad.readthedocs.io/en/latest/
ngspice_manual | ngspice documentation and manual | https://ngspice.sourceforge.io/docs.html
sky130_pdk | SkyWater SKY130 open PDK | https://skywater-pdk.readthedocs.io/en/main/
k8s_rel | Kubernetes: Releases and support | https://kubernetes.io/releases/
opengitops | OpenGitOps principles | https://opengitops.dev/
systemd_svc | systemd.service manual | https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html
systemd_exec | systemd.exec manual | https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html
journalctl_doc | journalctl manual | https://man7.org/linux/man-pages/man1/journalctl.1.html
cgroup7 | Linux kernel: Control Group v2 | https://docs.kernel.org/admin-guide/cgroup-v2.html
sc2086 | ShellCheck SC2086: quote to prevent splitting | https://www.shellcheck.net/wiki/SC2086
rfc1918 | RFC 1918: Address allocation for private internets | https://www.rfc-editor.org/rfc/rfc1918
rfc4632 | RFC 4632: Classless Inter-domain Routing | https://www.rfc-editor.org/rfc/rfc4632
rfc1034 | RFC 1034: Domain names, concepts and facilities | https://www.rfc-editor.org/rfc/rfc1034
ss_man | ss manual | https://man7.org/linux/man-pages/man8/ss.8.html
tcp7 | tcp(7): TCP protocol on Linux | https://man7.org/linux/man-pages/man7/tcp.7.html
openssh_rel | OpenSSH release notes | https://www.openssh.com/releasenotes.html
openssh_pq | OpenSSH: post-quantum cryptography | https://www.openssh.com/pq.html
sshd_config | sshd_config manual | https://man.openbsd.org/sshd_config
ssh_config | ssh_config manual | https://man.openbsd.org/ssh_config
tbd | Trunk Based Development | https://trunkbaseddevelopment.com/
semver | Semantic Versioning 2.0.0 | https://semver.org/
conv_commits | Conventional Commits 1.0.0 | https://www.conventionalcommits.org/en/v1.0.0/
gha_sec | GitHub Actions: Secure use reference | https://docs.github.com/en/actions/reference/security/secure-use
gha_oidc | GitHub Actions: OpenID Connect | https://docs.github.com/en/actions/concepts/security/openid-connect
gha_syntax | GitHub Actions: Workflow syntax | https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
slsa12 | SLSA specification 1.2 | https://slsa.dev/spec/v1.2/
owasp_cicd | OWASP Top 10 CI/CD Security Risks | https://owasp.org/www-project-top-10-ci-cd-security-risks/
yaml12 | YAML 1.2.2 specification | https://yaml.org/spec/1.2.2/
pyyaml | PyYAML documentation | https://pyyaml.org/wiki/PyYAMLDocumentation
ansible_play | Ansible playbooks | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_intro.html
ansible_prec | Ansible: Using variables and their precedence | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_variables.html
ansible_check | Ansible: Check mode and diff mode | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html
tf_state | Terraform: State | https://developer.hashicorp.com/terraform/language/state
tf_plan | Terraform: the plan command | https://developer.hashicorp.com/terraform/cli/commands/plan
tofu_enc | OpenTofu: State and plan encryption | https://opentofu.org/docs/language/state/encryption/
k8s_deploy | Kubernetes: Deployments | https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
sre_canary | Google SRE workbook: Canarying releases | https://sre.google/workbook/canarying-releases/
dora_metrics | DORA: software delivery performance metrics, the five | https://dora.dev/guides/dora-metrics/
expand_contract | Martin Fowler: Parallel change | https://martinfowler.com/bliki/ParallelChange.html
ns7 | namespaces(7): Linux namespaces | https://man7.org/linux/man-pages/man7/namespaces.7.html
oci_specs | Open Container Initiative specifications | https://opencontainers.org/
docker_bp | Docker: Building best practices | https://docs.docker.com/build/building/best-practices/
k8s_comp | Kubernetes components | https://kubernetes.io/docs/concepts/overview/components/
k8s_debug | Kubernetes: Debug applications | https://kubernetes.io/docs/tasks/debug/debug-application/
k8s_res | Kubernetes: Resource management for Pods and containers | https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/
k8s_qos | Kubernetes: Pod Quality of Service classes | https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/
k8s_probe | Kubernetes: Liveness, readiness and startup probes | https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/
k8s_hpa | Kubernetes: Horizontal Pod Autoscaling | https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/
k8s_pdb | Kubernetes: Disruptions | https://kubernetes.io/docs/concepts/workloads/pods/disruptions/
k8s_svc | Kubernetes: Service | https://kubernetes.io/docs/concepts/services-networking/service/
k8s_gw | Kubernetes: Gateway API | https://kubernetes.io/docs/concepts/services-networking/gateway/
k8s_ing | Kubernetes: Ingress NGINX retirement | https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/
k8s_np | Kubernetes: Network Policies | https://kubernetes.io/docs/concepts/services-networking/network-policies/
k8s_pss | Kubernetes: Pod Security Standards | https://kubernetes.io/docs/concepts/security/pod-security-standards/
helm4 | Helm 4 overview | https://helm.sh/docs/overview/
helm_values | Helm: Values files | https://helm.sh/docs/chart_template_guide/values_files/
helm_charts | Helm: Charts | https://helm.sh/docs/topics/charts/
kustomize | Kubernetes: Kustomize | https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/
argocd_doc | Argo CD documentation | https://argo-cd.readthedocs.io/en/stable/
flux_doc | Flux documentation | https://fluxcd.io/flux/
nginx_lb | nginx: HTTP load balancing | https://nginx.org/en/docs/http/load_balancing.html
nginx_up | nginx: the upstream module | https://nginx.org/en/docs/http/ngx_http_upstream_module.html
rfc5424 | RFC 5424: The syslog protocol | https://www.rfc-editor.org/rfc/rfc5424
otel_log | OpenTelemetry: Logs data model | https://opentelemetry.io/docs/specs/otel/logs/data-model/
otel_signals | OpenTelemetry: Signals | https://opentelemetry.io/docs/concepts/signals/
prom_fn | Prometheus: Query functions | https://prometheus.io/docs/prometheus/latest/querying/functions/
prom_hist | Prometheus: Histograms and summaries | https://prometheus.io/docs/practices/histograms/
prom_alert | Prometheus: Alerting practices | https://prometheus.io/docs/practices/alerting/
sre_monitoring | Google SRE: Monitoring distributed systems | https://sre.google/sre-book/monitoring-distributed-systems/
sre_alerting | Google SRE workbook: Alerting on SLOs | https://sre.google/workbook/alerting-on-slos/
sre_postmortem | Google SRE: Postmortem culture | https://sre.google/sre-book/postmortem-culture/
nft_wiki | nftables wiki | https://wiki.nftables.org/
nft_man | nft manual | https://www.netfilter.org/projects/nftables/manpage.html
aws_share | AWS: Shared responsibility model | https://aws.amazon.com/compliance/shared-responsibility-model/
iam_eval | AWS IAM: Policy evaluation logic | https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html
iam_bp | AWS IAM: Security best practices | https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html
aws_sg | AWS VPC: Security groups and network ACLs | https://docs.aws.amazon.com/vpc/latest/userguide/infrastructure-security.html
aws_imds | AWS EC2: Instance metadata service | https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html
claude_hooks | Claude Code: Hooks reference | https://code.claude.com/docs/en/hooks
codex_sandbox | OpenAI Codex: Sandboxing | https://learn.chatgpt.com/docs/sandboxing
git_worktree | Git: git-worktree manual | https://git-scm.com/docs/git-worktree
ha_automode | Anthropic: Claude Code auto mode (25 Mar 2026) | https://www.anthropic.com/engineering/claude-code-auto-mode
ha_bockeler | Böckeler: Harness engineering for coding agent users (2 Apr 2026) | https://martinfowler.com/articles/harness-engineering.html
ha_ccompiler | Anthropic: Building a C compiler with a team of parallel Claudes | https://www.anthropic.com/engineering/building-c-compiler
ha_design | Anthropic: Harness design for long-running application development (24 Mar 2026) | https://www.anthropic.com/engineering/harness-design-long-running-apps
ha_hashimoto | Hashimoto: My AI Adoption Journey (5 Feb 2026) | https://mitchellh.com/writing/my-ai-adoption-journey
ha_jain | Jain: Are Harnesses Worth the Cost? (13 Oct 2026) | https://martinfowler.com/articles/are-harnesses-worth-the-cost.html
ha_long | Anthropic: Effective harnesses for long-running agents (26 Nov 2025) | https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
ha_managed | Anthropic: Scaling Managed Agents (8 Apr 2026) | https://www.anthropic.com/engineering/managed-agents
ha_marmelab | Marmelab: The state of AI harness engineering (24 Sep 2026) | https://marmelab.com/blog/2026/09/24/the-state-of-ai-harness-engineering-2026.html
ha_openai | OpenAI: Harness engineering (11 Feb 2026) | https://openai.com/index/harness-engineering/
ha_sandbox | Claude Code: Sandboxing | https://code.claude.com/docs/en/sandboxing
ha_tools | Anthropic: Writing effective tools for agents | https://www.anthropic.com/engineering/writing-tools-for-agents
gh_events | GitHub Actions: Events that trigger workflows | https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
gh_lock | GitHub Actions: Workflow dependency lockfiles | https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles
gh_push | GitHub: Push protection | https://docs.github.com/en/code-security/concepts/secret-security/push-protection
owasp25 | OWASP Top 10:2025 | https://top10.owasp.org/2025/
owasp25_a01 | OWASP A01:2025 Broken Access Control | https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/
owasp25_a02 | OWASP A02:2025 Security Misconfiguration | https://top10.owasp.org/2025/A02_2025-Security_Misconfiguration/
owasp25_a03 | OWASP A03:2025 Software Supply Chain Failures | https://top10.owasp.org/2025/A03_2025-Software_Supply_Chain_Failures/
owasp25_a09 | OWASP A09:2025 Security Logging and Alerting Failures | https://top10.owasp.org/2025/A09_2025-Security_Logging_and_Alerting_Failures/
owasp25_a10 | OWASP A10:2025 Mishandling of Exceptional Conditions | https://top10.owasp.org/2025/A10_2025-Mishandling_of_Exceptional_Conditions/
py_hmac | Python: hmac | https://docs.python.org/3/library/hmac.html
py_pickle | Python: pickle | https://docs.python.org/3/library/pickle.html
py_sec | Python: Security considerations | https://docs.python.org/3/library/security_warnings.html
py_secrets | Python: secrets | https://docs.python.org/3/library/secrets.html
sc_argon | OWASP: Password Storage Cheat Sheet | https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
sc_asvs | OWASP ASVS 5.0 | https://asvs.owasp.org/
sc_attack | MITRE ATT&CK: Updates | https://attack.mitre.org/resources/updates/
sc_auditd | Linux manual: auditctl(8) | https://man7.org/linux/man-pages/man8/auditctl.8.html
sc_bod | CISA BOD 26-04: Prioritizing Security Updates Based on Risk (10 Jun 2026) | https://www.cisa.gov/news-events/directives/bod-26-04-prioritizing-security-updates-based-risk
sc_cacao | OASIS: CACAO Security Playbooks 2.0 | https://docs.oasis-open.org/cacao/security-playbooks/v2.0/security-playbooks-v2.0.html
sc_cis | CIS Critical Security Controls | https://www.cisecurity.org/controls/cis-controls-list
sc_csf | NIST Cybersecurity Framework 2.0 | https://www.nist.gov/cyberframework
sc_csp | OWASP: Content Security Policy Cheat Sheet | https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html
sc_cvss4 | FIRST: CVSS 4.0 specification | https://www.first.org/cvss/v4.0/specification-document
sc_epss | FIRST: Exploit Prediction Scoring System | https://www.first.org/epss/
sc_ir61 | NIST SP 800-61 Rev. 3: Incident Response Recommendations (Apr 2025) | https://csrc.nist.gov/pubs/sp/800/61/r3/final
sc_kev | CISA: Known Exploited Vulnerabilities Catalog | https://www.cisa.gov/known-exploited-vulnerabilities-catalog
sc_landlock | Linux kernel: Landlock, unprivileged access control | https://docs.kernel.org/userspace-api/landlock.html
sc_log92 | NIST SP 800-92 Rev. 1 (draft): Log Management Planning Guide | https://csrc.nist.gov/pubs/sp/800/92/r1/ipd
sc_logbest | CISA and partners: Best Practices for Event Logging and Threat Detection | https://www.cisa.gov/resources-tools/resources/best-practices-event-logging-and-threat-detection
sc_nist115 | NIST SP 800-115: Technical Guide to Information Security Testing | https://csrc.nist.gov/pubs/sp/800/115/final
sc_ocsf | Open Cybersecurity Schema Framework | https://schema.ocsf.io/
sc_pyramid | Bianco: The Pyramid of Pain | https://detect-respond.blogspot.com/2013/03/the-pyramid-of-pain.html
sc_ransom | CISA: #StopRansomware Guide | https://www.cisa.gov/stopransomware/ransomware-guide
sc_rfc3227 | RFC 3227: Evidence Collection and Archiving | https://www.rfc-editor.org/rfc/rfc3227
sc_seccomp | Linux kernel: Seccomp BPF | https://docs.kernel.org/userspace-api/seccomp_filter.html
sc_sigma | Sigma: Rules | https://sigmahq.io/docs/basics/rules.html
sc_sigma_cond | Sigma: Conditions | https://sigmahq.io/docs/basics/conditions.html
sc_sigma_corr | Sigma: Correlations | https://sigmahq.io/docs/meta/correlations.html
sc_tls | Mozilla: Server Side TLS | https://wiki.mozilla.org/Security/Server_Side_TLS
sc_tm | Threat Modeling Manifesto | https://www.threatmodelingmanifesto.org/
sc_tm_cs | OWASP: Threat Modeling Cheat Sheet | https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html
sc_waf | AWS Well-Architected: Security pillar | https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html
sc_wstg | OWASP: Web Security Testing Guide | https://owasp.org/www-project-web-security-testing-guide/
sc_zt | NIST SP 800-207: Zero Trust Architecture | https://csrc.nist.gov/pubs/sp/800/207/final
""".strip().splitlines())}
