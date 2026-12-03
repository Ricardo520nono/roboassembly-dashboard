# RoboAssembly 交接文档（给 Codex）

更新：2026-12-02 晚（美东时间）。项目负责人兼对接人：Jixian（GitHub `Ricardo520nono`）。
读完这一份就能开工；旧方向只在第 8 节简述。

## 0. 工作约定（先读）

- 用中文回复用户；所有时间写美东时间（New York），不写 UTC。
- 用户已授权：可以自己判断改代码、起实验，不用反复确认。用户自己的 GitHub 仓库可以直接 push、合 PR、改设置。
- 硬规矩：
  - 在新目录里工作，不改冻结版本、旧的运行目录、别人的进程和文件。
  - GPU：只用空闲卡。**4DCB（4DCodeBench）优先级最高，RoboAssembly 跟它冲突时一律让路**；不要停用户自己的 `rax4d` 任务。对用户项目以外的作业，空闲资源随便用。
  - 不在任何仓库、文档里写密码、token、API key、auth.json。
  - Oracle（脚本示范）每个任务成功一次就够，不要在它上面花太多时间；精力放在 agent 真跑的结果上。
- 汇报风格：先给结论，图/视频优先，字少；不汇报已废弃的配置和尝试。

## 1. 当前主线一句话

做一个 **EFE 风格的装配 benchmark**：把 coding agent 当作机器人策略（agent as policy），在仿真里让它用双臂灵巧手完成多步装配。
配置照搬 EFE（Embodied First Exam，https://www.embodied-first-exam.ai/ ，代码 `github.com/mll-lab-nu/embodied-first-exam` 的 `tasks/dexhand`、`images/dexhand`）的 DexHand suite：

- MuJoCo 3.4.0（只用 CPU 也能跑，渲染有 GPU 更快）
- 天机 Marvin Pro 双臂（2×7 轴）+ 每只手腕一只 Sharpa Wave 灵巧手（22 个手指驱动）
- 动作：每行 58 维关节位置（14 臂 + 2×22 手指），50 Hz；物理步长 2 ms
- 只做仿真，实验室没有这套硬件
- 和 EFE 的区别：EFE 的装配类任务是单步、0/1 判分；我们做多零件的整机装配，带分阶段进度和部分分（参考 NVIDIA RobotTT 的任务风格）

## 2. 机器和路径

| 位置 | 用途 | 路径 |
|---|---|---|
| MacBook Pro（`RicardodeMacBook-Pro`） | 小车任务的 Astra 跑分就在这台上；Codex CLI 已登录 | `/Users/ricardo/AI Project/RSS-RoboAssembly/` |
| Mac mini（`ricardowudeMac-Mini`） | 11/11 起的主开发机（4DCB 主要在这台） | `/Users/ricardowu/AI Project/` |
| maxwell（`maxwell.poly.edu`，8×RTX 6000 Ada） | **接下来的主工作区**，渲染和实验放这里 | 我们的目录 `/local_data/jw10014/`（`/local_data` 配额接近满，注意清理） |
| torch（NYU HPC，Slurm） | 备用，大批 CPU 作业 | 账号 `jw10014`；可用 Slurm 账户 `torch_pr_49_tandon_advanced`（默认的 `users` 会被拒）；断线后要用户重新做 MFA |

- 两台服务器都用用户 Mac 上 `~/.ssh/config` 里的别名：`ssh maxwell`、`ssh torch`，用户名 `jw10014`。
- maxwell 上还没有 MuJoCo/EFE 环境，第一件事就是装（见第 6 节）。
- maxwell 上的 Isaac Sim 装在同事目录 `/local_data/yz11445/tools/isaacsim-4.5`（只读用，日志/缓存只写到 `/local_data/jw10014`）；新主线用 MuJoCo，基本用不到 Isaac。

### 代码和结果在哪

MacBook 上 `/Users/ricardo/AI Project/RSS-RoboAssembly/`：

- `toy-car-bench/` 小车任务：
  - `code/car/`：场景、判定、IK、oracle 工具库（`scene.py checker.py runtime.py author.py oracle_lib.py validate.py ...`）
  - `std/car_std/`：EFE standard 评测服务 + agent 启动脚本（详见其中 `README.md`）
    - `sim/`：服务端（EFE 的 `server.py` 等 + 小车的 `scene.py/checker.py/runtime.py`、`replay.py`、`car_grade.py`）
    - `tools/`：agent 端（`rcb_client.py`、MCP 服务 `efe_mcp/`：spec/observe/submit/reset/kinematics/finish）
    - `instruction.md`：给 agent 的题面；`run_agent.sh`、`run_local.sh`、`finalize_local.sh`
    - `mac_patches.diff`：Mac 上需要的补丁（天机碰撞网格的哈希重新固定、路径加引号、codex 的 MCP 审批模式）
  - `results/astra-01|02|03/`：三次 Astra 跑分（`final.json`、`progress.log`、`codex.jsonl`、`replay.mp4`）和 `results/COMPARISON.md`
  - `render/`：网站用视频的渲染脚本和输出
  - `car_code.tgz`、`car_std.tgz`：上面两套代码的打包，方便传到服务器
- `benchmark-factory/`（2026-12-02 刚同步过来）：
  - `fun9/`：11 个工厂场景的仿真代码。`_suite/` 是共用底座（`studio.py` 场景/Session，`meshlib.py`，`textures.py`，`vtools.py`，`tex/` 贴图），每个场景一个目录 `<scene>/<scene>.py`
  - `toy-car/`：小车原型的 README、代码、`oracle/trajectory.npz`（oracle 成功轨迹，11820×58）
  - `factory_task_taxonomy.png`：6 类装配工艺的分类图

网站仓库：`https://github.com/Ricardo520nono/roboassembly-dashboard`（就是本仓库）。

## 3. 小车任务（toy_car_assembly）现状：已跑通

**场景**：蓝色车身（两侧 4 根 11 mm 车轴，车顶 2 个方形插座）+ 黄色车顶（2 根销钉，单边间隙 1.5 mm）+ 4 个轮子（孔径 13.6 mm，开局平躺，要先翻立再推上轴）。桌高 0.70 m，机器人在原点朝 +x。相机 `front`、`overview`、`top`。

**判定**（`checker.py`，只读仿真状态）：
- 5 项，顺序不限：车顶（xy ≤ 3 mm、z ≤ 2 mm、倾斜 ≤ 5°），4 个轮子（轴线夹角 ≤ 8°、径向 ≤ 2.5 mm、推进 ≥ 90%）
- 成功：5 项到位 + 手不碰车 + 所有零件速度 ≤ 0.01 m/s，保持 1 s
- 部分分：`(到位项数 + 是否成功) / 6`（EFE 只有 0/1，这是我们加的）
- 立即失败：臂或底座碰撞、零件掉到桌面下 15 mm、离开工作区、车身倾斜 > 30°、数值不稳定、超步数

**Oracle**：脚本示范得分 1.0（第 11504 控制步），轨迹 `trajectory.npz`，新进程回放也成功，并经 EFE 评测服务验证。关键技巧：轮子竖放进托盘；手指竖直向下夹面；只绕夹持轴倾斜手腕让车顶保持水平；先部分套上、松手再从外侧推；接触时不做积分修正。

**Agent 跑分**（Codex CLI + `gpt-6-astra`，EFE standard 模式：只给 RGB-D 和本体读数，最多 20 次 reset，调 finish 结束，只判最后一局）：

| 运行 | 推理强度 | 时限 | 结果 | reset | 用时 |
|---|---|---|---|---|---|
| astra-01 | xhigh | 1 h，用了全局 `~/.codex` | 0 分，一个动作都没发 | 0 | 到时被停 |
| astra-02 | xhigh | 4 h，干净 CODEX_HOME | **成功 1.0** | 14（第 15 局成功） | 2 h 58 m |
| astra-03 | high | 4 h，干净 CODEX_HOME | **成功 1.0** | 13（第 14 局成功） | 3 h 00 m |

- 两次都检查过：agent 没读仿真、判分、oracle 源码。
- astra-02 的策略里有把车身往机器人方向推的动作（引出第 7 节的未决事项）。
- **已知小 bug**：`replay.py` 重新仿真时 `video.json` 里的 success 是 false，但最终状态哈希和线上判分一致，以线上判定为准。待查 `replay.py` 和服务端成功锁存逻辑的差别。

**启动一次跑分**（在 `std/car_std/` 下）：

```bash
./setup.sh                                   # 一次性：venv、拉 EFE、准备手和臂的模型；最后打印 start state OK
RCB_WALL_CLOCK_S=14400 ./run_agent.sh runs/astra-04 gpt-6-astra high
# 结果：runs/astra-04/data/final.json（success、partial_score、items）、replay.mp4
# 只起服务调试：./run_local.sh runs/dbg  →  rcb_client.py 连 http://localhost:8000  →  ./finalize_local.sh runs/dbg
```

`run_agent.sh` 默认每次复制一个干净的 CODEX_HOME（只含登录链接和 efe-robot MCP 配置），避免记忆串到下一次；时限上限 14400 s（EFE 上限）。

## 4. 11 个工厂场景现状：搭好了，没有机器人示范

场景：toycar（外观升级版小车）、circuit（RobotTT 式积木电路）、musicbox 八音盒、clock 摆钟机芯、bikechain 自行车上链、shoelace 穿鞋带、guitar 吉他上弦调音、clickpen 按动圆珠笔、marblerun 弹珠轨道、ziptie 扎带、spintop 竞技陀螺。

- 每个场景的判定阶段都在**脚本验证**里通过了（用外力或直接摆放把零件装进去，验证物理和判定），**还不是机器人操作**。
- 已知简化：链条/扎带/鞋带的缠绕是运动学摆放；吉他上弦是滑动 + 画出来的缠绕；电路的马达扭矩由判定器施加；笔的卡位是等式约束状态机。
- 用户要求：场景外观必须精致好看。
- 运行（先用小车的 `setup.sh` 装好 EFE 资源和 venv；把 `<scene>.py` 放进 `_suite/scenes/`）：

```bash
cd benchmark-factory/fun9/_suite
python snapall.py scenes.<scene> out.png    # 三视角截图
python validate.py scenes.<scene> out/      # 脚本验证 + 视频
```

## 5. 网站（本仓库）

- 线上：https://jixianwu.com/roboassembly-dashboard/ ，GitHub Pages 直接发布 `main` 根目录，无构建。
- 布局仿 EFE 的 suites 页。suite 列表在 `data/suites.json`；任务页 `tasks/<id>/index.html`，视频和封面 `media/<id>/`；共用样式和脚本 `assets/site.css`、`assets/site.js`。
- 已上线：Factory suite（11 个场景，各有任务页和脚本验证视频）、Toy suite（小车任务页：oracle 示范按钮 + astra-01/02/03 表格，点行切视频）。Furniture 还是占位。
- 网站视频机位（EFE 风格侧后方）：自由相机 lookat (0.42, 0, 0.86)、距离 1.95、方位角 45°、俯仰 -30°，960×540。视频要压缩后再放进仓库。
- 本地预览：`python3 -m http.server`，打开 http://localhost:8000/suites/
- 协作者：用户本人和 `huihui123-cmd`。推送前先 `git pull`，可能有别的会话同时在推。

## 6. 下一步（按优先级）

1. **在 maxwell 上搭 MuJoCo 环境**：`/local_data/jw10014/` 下新建目录，传 `car_code.tgz`、`car_std.tgz`（EFE 手臂资产约 350 MB，`setup.sh` 会拉）。用 `MUJOCO_GL=egl` 走 GPU 渲染。先用 oracle 轨迹回放 + 渲一段视频验收。之后所有渲染都在这里做（云端/CPU 软件渲染约 1.3 s/帧，太慢）。选卡前看 `nvidia-smi`，避开 4DCB 和 rax4d。
2. **torch**：确认 `torch_pr_49_tandon_advanced` 账户还能提交；不行就提醒用户申请 allocation。大批 CPU 跑分可放这里。
3. **11 个场景的机器人 oracle**：每个场景一条真实执行成功的轨迹（成功一次即可），然后渲染上网站，替换脚本验证视频。
4. **按 EFE 任务目录格式打包**每个场景：`instruction.md`、`task.toml`、Dockerfile、tests，复用 `car_std` 的 standard 服务。
5. **在 11 个场景上跑 Astra**（同小车的设置），结果放网站 Runs/Leaderboard。
6. 修 `replay.py` 成功判定不一致的问题。

## 7. 等用户拍板的事

- 小车是否加一条"车身平移超过 X cm 判失败"，防止 agent 推车身这类做法（X 未定）。
- 4 小时时限是否作为小车任务（以及整个 suite）的正式设置。
- benchmark 的副轴（能力维度等）暂不定义，用户只定了主轴：装配工艺类型（插入、紧固、卡扣/压装、传动啮合、柔性件、整机装配）。

## 8. 旧方向（只作背景，不用继续）

- 10 月：在 Isaac Sim 里用 FANUC CRX-10iA/L + 平行夹爪做碎片拼合（fragment_suite、skull），agent 框架先后试了 v17/v20 harness、RAX（explore→compile→rehearse）。只有 original2 等少数成功；skull 课程 11/05 全部失败后暂停。代码在 MacBook `RSS-RoboAssembly/workspaces/` 和 maxwell `/local_data/jw10014/campaigns/`。
- 11/11–11/12：碗/杯/瓶 3 个场景的数据管线（团队仓库 `github.com/jingz6676/RoboAssembly` 的 `wjx-data-pipeline` 分支 `data_pipeline/`）+ EmbodiedEvo 方法移植，结果碗 5/5、杯 5/5、瓶 2/5。
- 数据格式规范仓库：`github.com/Ricardo520nono/embodied-ai-foundation`。
- 这些线都已停，除非用户提起，不要恢复。
