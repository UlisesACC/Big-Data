# Reproducir el resumen experimental local

La inferencia registrada utilizó `llama-server` de llama.cpp b7190, Qwen2.5-0.5B-Instruct cuantizado en Q4_K_M, temperatura 0 y semilla 42. Los pesos se distribuyen desde el proyecto del cuantizador y el modelo original tiene licencia Apache 2.0. Se enviaron al servidor local dos errores agregados y su significado. [Versión de llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b7190) · [Pesos fijados](https://huggingface.co/bartowski/Qwen2.5-0.5B-Instruct-GGUF/tree/41ba88dbac95fed2528c92514c131d73eb5a174b) · [Modelo original](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)

1. Instale el binario `llama-server` de la versión indicada para su plataforma. Coloque sus bibliotecas dinámicas junto al ejecutable conforme al paquete.
2. Desde la raíz, descargue los pesos, compruebe el hash y mantenga el servidor local en esta terminal.

```bash
mkdir -p build/llm
curl -fL https://huggingface.co/bartowski/Qwen2.5-0.5B-Instruct-GGUF/resolve/41ba88dbac95fed2528c92514c131d73eb5a174b/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf -o build/llm/qwen.gguf
python -c "from src.datos import checksum; assert checksum('build/llm/qwen.gguf') == '6eb923e7d26e9cea28811e1a8e852009b21242fb157b26149d3b188f3a8c8653'"
llama-server -m build/llm/qwen.gguf -t 2 -c 2048 --host 127.0.0.1 --port 18989 --alias qwen-aula
```

3. En otra terminal con el entorno Python activado, genere las métricas y las dos modalidades de redacción.

```bash
python -m src.modelos
python -m src.resumen_llm --libre --salida build/resultados/resumen_libre.json
python -m src.resumen_llm
```

El modo libre conserva la respuesta literal y comprueba el conjunto de números mencionados. Esa prueba por sí sola no comprueba el significado. En la modalidad con gramática, el modelo escoge cómo expresar una comparación de valores fijos y el sistema valida además la asociación de cada cifra con su referencia. Ambos resultados se pueden inspeccionar en la [práctica 07](../practicas/07_analitica_empresarial/README.md). Para repetir el cierre de fase con inferencia activa, añada `--llm http://127.0.0.1:18989/v1/chat/completions` al verificador. Otras familias de modelos, cuantizaciones o versiones pueden redactar de manera distinta.
