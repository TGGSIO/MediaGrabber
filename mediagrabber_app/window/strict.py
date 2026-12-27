"""
Mac et Linux : pywebview et notre page, sans eval().

La page interdit d'exécuter du texte comme du code (Content-Security-Policy), ce que pywebview fait à deux endroits.
WebView2 laisse passer, WebKit et Qt non : la page ne pouvait plus rien demander au moteur. On remplace ces deux endroits.
"""

_BUILT = '''new Function(
        sanitize_params(params),
        funcBody
      )'''
_PLAIN = '''(function (name) {
        return function () {
          var id = (Math.random() + "").substring(2), args = Array.prototype.slice.call(arguments);
          var promise = new Promise(function (resolve, reject) { window.pywebview._checkValue(name, resolve, reject, id); });
          window.pywebview._jsApiCallback(name, args, id);
          return promise;
        };
      })(funcName)'''


def without_eval(code):
    if code.count(_BUILT) != 1: raise RuntimeError("pywebview a changé : window/strict.py est à revoir")
    return code.replace(_BUILT, _PLAIN)


def prepare():
    """Avant d'ouvrir la fenêtre."""
    from webview import util
    original = util.load_js_files
    def load(window, platform):
        api, finish = original(window, platform)
        return without_eval(api), finish
    util.load_js_files = load


def answer_directly(window):
    """Les réponses du moteur : WebKit et Qt savent les exécuter sans passer par eval()."""
    window.evaluate_js = lambda script, callback=None: window.run_js(script)
