# Публикация на GitHub Pages

В репозитории подготовлен workflow **Deploy AFTERHOURS to GitHub Pages**. Он запускается вручную из вкладки Actions после того, как изменения попадут в основную ветку.

1. Открой Settings → Pages и проверь, что Pages доступен для репозитория.
2. В Source выбери GitHub Actions, если GitHub предлагает этот шаг.
3. После слияния PR открой Actions → Deploy AFTERHOURS to GitHub Pages → Run workflow.
4. Дождись успешного завершения и открой выданный GitHub Pages URL.

**Важно:** репозиторий MAX-TG-BRIDGE сейчас приватный. GitHub Pages включён для публичных репозиториев на GitHub Free; для частного репозитория требуется подходящий платный план. Сам факт приватности исходного репозитория не гарантирует приватность опубликованного сайта: опубликованные Pages могут быть общедоступны. Не включай публикацию, если не готов сделать сайт доступным по ссылке. См. [официальную документацию GitHub](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).