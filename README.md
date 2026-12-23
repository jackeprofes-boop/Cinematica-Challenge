# Cinemática Challenge

**Versão 1.0.0 · Python 3.10+ · Tkinter**

Protótipo de jogo digital educacional destinado ao ensino de Cinemática. Integra desafios, feedback formativo, gráficos interativos e um laboratório de simulação de movimento unidimensional. Projeto acadêmico de Jackeline Ribeiro Figueredo, no âmbito da Especialização em Mídias Integradas na Educação do Instituto Federal de Santa Catarina (IFSC).

![Interface inicial](imagens/01_painel_inicial.png)

## Objetivo pedagógico

Disponibilizar um recurso que permita explorar relações entre posição, deslocamento, velocidade e aceleração, associando resolução de problemas e experimentação computacional. O material pode subsidiar atividades de ensino de Física, sem substituir a mediação docente.

**English:** Cinemática Challenge is an educational desktop game for introductory kinematics. It combines problem-solving, explanatory feedback, interactive plots and a virtual laboratory for one-dimensional motion. It runs locally using Python and Tkinter, with no third-party Python packages required. Its educational effectiveness has not yet been empirically evaluated.

## 1. Requisitos

- Python 3.10 ou superior (com Tkinter).
- Windows, macOS ou Linux com ambiente gráfico. No Windows, o instalador oficial do Python normalmente inclui Tcl/Tk.
- Nenhuma biblioteca externa é necessária.
- VS Code é opcional. Use a extensão Python da Microsoft para executar o código pelo editor.

## 2. Executar no Windows pelo VS Code

1. Extraia o arquivo ZIP.
2. Abra a pasta `cinematica_challenge` no VS Code (Arquivo > Abrir Pasta).
3. Abra `cinematica_challenge.py`.
4. Se necessário, use Ctrl+Shift+P, procure `Python: Select Interpreter` e selecione o Python instalado.
5. Abra o terminal integrado (Terminal > Novo Terminal) e execute:

```powershell
python cinematica_challenge.py
```

Se `python` não for reconhecido, tente `py cinematica_challenge.py`. Se nenhum funcionar, instale o Python pelo site oficial https://www.python.org/downloads/ e verifique a opção de adicioná-lo ao PATH. Para verificar se o Tkinter está disponível, execute `python -m tkinter` (ou `py -m tkinter`). No Linux, conforme a distribuição, pode ser necessário instalar o pacote `python3-tk`.

## 3. Recursos

- Cinco fases, com quatro questões cada: referencial e movimento; MRU; MRUV; leitura de gráficos; missão final.
- Alternativas embaralhadas, dicas, respostas comentadas e progressão por etapas.
- Pontuação de até 2.000 pontos: 100 por acerto inicial sem dica, 70 por acerto inicial com dica, 0 por erro. As revisões não alteram a primeira resposta.
- Laboratório com posição inicial, velocidade inicial, aceleração constante e duração configuráveis; seis exemplos de movimento; animação, pausa, reinício e controle manual do tempo.
- Gráficos posição × tempo, velocidade × tempo e aceleração × tempo; leitura numérica de posição, velocidade, aceleração, deslocamento e distância percorrida.
- Histórico local e exportação CSV com separador ponto e vírgula e codificação UTF-8 com BOM, adequada à abertura em planilhas.

## 4. Roteiro de exploração

No laboratório, escolha `MRUV • inversão`. O móvel começa na origem com velocidade inicial de 4 m/s e aceleração de -2 m/s². Pause ou arraste o controle de tempo para 2 s: a posição deverá ser 4 m e a velocidade, 0 m/s. Em 4 s, a posição retorna a 0 m e a distância percorrida é 8 m. Compare os gráficos de posição e velocidade e discuta a distinção entre distância e deslocamento.

## 5. Organização do código

- `Movimento`: modelo cinemático unidimensional, funções horárias e distância percorrida, incluindo inversão de sentido.
- `Questao`, `Fase`, `FASES`: banco didático, alternativas e explicações.
- `Grafico`, `Pista`: visualizações em Canvas do Tkinter.
- `Aplicacao`: interface, navegação, interação, simulação e relatório.
- `registrar`, `salvar`, `carregar`, `exportar_csv`: dados e persistência local.

O aplicativo armazena dados em `CinematicaChallenge/progresso.json`, dentro da pasta pessoal do usuário. Não solicita nome, e-mail ou senha e não transmite os registros pela rede. O histórico de uma instalação é compartilhado entre pessoas que utilizarem a mesma conta do sistema; para uma nova sessão independente, exporte os registros e reinicie o progresso.

## 6. Testes

```powershell
python -m unittest -v
```

O arquivo `test_cinematica.py` verifica funções físicas, inversões de movimento, estrutura do banco, pontuação, desbloqueio, persistência e exportação. Os testes não alteram o histórico pessoal, pois utilizam arquivos temporários.

## 7. Limites para o trabalho acadêmico

O modelo pressupõe movimento unidimensional com aceleração constante. A simulação da queda livre utiliza o eixo positivo para baixo e não representa colisão com o solo ou resistência do ar. A pista usa escala adaptativa. O jogo é um protótipo funcional, não uma intervenção pedagógica validada. Os registros são descritivos e não demonstram causalmente ganho de aprendizagem. A avaliação com estudantes, se realizada, deve seguir as orientações institucionais e éticas aplicáveis. Teste o aplicativo no computador de destino antes de uma apresentação ou utilização em sala.

## 8. Interface e documentação

| Recurso | Captura de tela |
|---|---|
| Painel inicial | [Figura 1](imagens/01_painel_inicial.png) |
| Desafio com gráfico | [Figura 2](imagens/02_desafio_grafico.png) |
| Feedback formativo | [Figura 3](imagens/03_feedback_formativo.png) |
| Laboratório virtual | [Figura 4](imagens/04_laboratorio_virtual.png) |
| Desempenho (dados demonstrativos) | [Figura 5](imagens/05_painel_desempenho_demonstrativo.png) |

![Laboratório virtual](imagens/04_laboratorio_virtual.png)

Os dados da Figura 5 são demonstrativos e não representam resultados de uma pesquisa com estudantes.

Consulte o [manual pedagógico](documentacao/manual.md), o [protocolo de validação](documentacao/testes.md) e o [histórico de versões](CHANGELOG.md).

## 9. Citação e licença

Metadados de citação disponíveis em [CITATION.cff](CITATION.cff). DOI ainda não atribuído. Licença proposta para publicação: MIT (arquivo [LICENSE](LICENSE)). O desenvolvimento do protótipo contou com assistência de IA generativa (ChatGPT); a revisão acadêmica, a conferência de resultados e a aprovação da versão para divulgação cabem à responsável pelo projeto, conforme as normas institucionais.
