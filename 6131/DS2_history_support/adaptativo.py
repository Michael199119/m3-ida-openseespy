"""Newton con subdivisión local y recuperación en el paso mínimo."""
import math

ALTERNATIVAS = (("NewtonLineSearch",), ("KrylovNewton",), ("ModifiedNewton", "-initial"))

def avanzar(ops, paso, guardar, registrar, max_nivel=5):
    if not math.isfinite(paso) or paso <= 0 or not isinstance(max_nivel,int) or max_nivel < 0:
        raise ValueError("Paso o nivel inválido")

    def intentar(h, nivel):
        inicio = ops.getTime()
        metodos = (("Newton",),)
        if nivel == max_nivel:
            metodos += ALTERNATIVAS
        for metodo in metodos:
            alternativo = metodo != ("Newton",)
            try:
                if alternativo:
                    ops.algorithm(*metodo)
                codigo = ops.analyze(1,h)
                actual = ops.getTime()
                if codigo or alternativo or nivel:
                    registrar(inicio,h,nivel,codigo,actual," ".join(metodo),ops.testIter())
                esperado = inicio if codigo else inicio+h
                if not math.isclose(actual,esperado,rel_tol=0,abs_tol=1e-10):
                    raise RuntimeError(f"Tiempo inconsistente en {metodo}: {actual} frente a {esperado}")
                if not codigo:
                    guardar()
                    return
                if codigo != -3:
                    raise RuntimeError(f"Error de análisis {codigo} en t={inicio}")
            finally:
                if alternativo:
                    ops.algorithm("Newton")
        if nivel >= max_nivel:
            raise RuntimeError(f"No convergió en t={inicio}, paso={h}, nivel={nivel}")
        intentar(h/2,nivel+1)
        intentar(h/2,nivel+1)

    intentar(paso,0)
