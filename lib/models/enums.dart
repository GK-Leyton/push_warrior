/// Tier de un monstruo: agrupación visual + jerarquía narrativa.
enum MonstruoTier {
  general,
  elite,
  jefe,
  rey,
  emperador,
  leyenda;

  String toValue() => name;

  static MonstruoTier fromValue(dynamic value) {
    if (value == null) return MonstruoTier.general;
    final str = value.toString();
    return MonstruoTier.values.firstWhere(
      (e) => e.name == str,
      orElse: () => MonstruoTier.general,
    );
  }

  String get etiqueta {
    switch (this) {
      case MonstruoTier.general:   return 'General';
      case MonstruoTier.elite:     return 'Élite';
      case MonstruoTier.jefe:      return 'Jefe';
      case MonstruoTier.rey:       return 'Rey';
      case MonstruoTier.emperador: return 'Emperador';
      case MonstruoTier.leyenda:   return 'Leyenda';
    }
  }
}

/// Tier de un bioma: usado como guía de progresión / dificultad sugerida.
enum BiomaTier {
  inicial,
  intermedio,
  avanzado,
  legendario;

  String toValue() => name;

  static BiomaTier fromValue(dynamic value) {
    if (value == null) return BiomaTier.inicial;
    final str = value.toString();
    return BiomaTier.values.firstWhere(
      (e) => e.name == str,
      orElse: () => BiomaTier.inicial,
    );
  }

  String get etiqueta {
    switch (this) {
      case BiomaTier.inicial:     return 'Inicial';
      case BiomaTier.intermedio:  return 'Intermedio';
      case BiomaTier.avanzado:    return 'Avanzado';
      case BiomaTier.legendario:  return 'Legendario';
    }
  }
}

/// Eventos que afectan a un monstruo dentro de un encuentro concreto.
enum EventoMonstruo {
  furia,
  escudo,
  regeneracion,
  enrageProgresivo,
  contraataque,
  inmunidadTemporal,
  multiplicacion,
  curacionSagrada,
  quebrantable,
  ecoMaldito,
  vampiro,
  espinas,
  corazaAlterna,
  fenix,
  enjambre,
  lasDesgracias,
  tusFantasmas,
  ataqueTelegrafiado,
  adaptacion,
  refuerzos,
  economia;

  String toValue() => name;

  static EventoMonstruo? fromValue(dynamic value) {
    if (value == null) return null;
    final str = value.toString();
    for (final e in EventoMonstruo.values) {
      if (e.name == str) return e;
    }
    return null;
  }

  String get etiqueta {
    switch (this) {
      case EventoMonstruo.furia:             return 'Furia';
      case EventoMonstruo.escudo:            return 'Escudo';
      case EventoMonstruo.regeneracion:      return 'Regeneración';
      case EventoMonstruo.enrageProgresivo:  return 'Enrage progresivo';
      case EventoMonstruo.contraataque:      return 'Contraataque';
      case EventoMonstruo.inmunidadTemporal: return 'Inmunidad temporal';
      case EventoMonstruo.multiplicacion:    return 'Multiplicación';
      case EventoMonstruo.curacionSagrada:   return 'Curación sagrada';
      case EventoMonstruo.quebrantable:      return 'Un poco quebrantable';
      case EventoMonstruo.ecoMaldito:        return 'Eco maldito';
      case EventoMonstruo.vampiro:           return 'Vampiro';
      case EventoMonstruo.espinas:           return 'Espinas';
      case EventoMonstruo.corazaAlterna:     return 'Coraza alterna';
      case EventoMonstruo.fenix:             return 'Fénix';
      case EventoMonstruo.enjambre:          return 'Enjambre';
      case EventoMonstruo.lasDesgracias:     return 'Desgracia ajena';
      case EventoMonstruo.tusFantasmas:      return 'Tus fantasmas';
      case EventoMonstruo.ataqueTelegrafiado:return 'Ataque telegrafiado';
      case EventoMonstruo.adaptacion:        return 'Adaptación';
      case EventoMonstruo.refuerzos:         return 'Refuerzos';
      case EventoMonstruo.economia:          return 'Energía acumulada';
    }
  }

  String get descripcion {
    switch (this) {
      case EventoMonstruo.furia:
        return 'Al bajar de 30% HP gana +50% de daño y velocidad de ataque.';
      case EventoMonstruo.escudo:
        return 'Los primeros golpes recibidos hacen 0 daño.';
      case EventoMonstruo.regeneracion:
        return 'Si dejas de hacer reps por unos segundos, recupera vida.';
      case EventoMonstruo.enrageProgresivo:
        return 'Ataca más rápido cuanta menos vida le queda.';
      case EventoMonstruo.contraataque:
        return 'Al recibir daño te devuelve un porcentaje.';
      case EventoMonstruo.inmunidadTemporal:
        return 'Tiene ciclos cortos en los que no recibe daño.';
      case EventoMonstruo.multiplicacion:
        return 'Al morir aparece otro monstruo más débil.';
      case EventoMonstruo.curacionSagrada:
        return 'Cada pocos segundos tiene probabilidad de curarse parte de su vida máxima.';
      case EventoMonstruo.quebrantable:
        return 'Es indestructible salvo en breves ventanas de debilidad periódicas.';
      case EventoMonstruo.ecoMaldito:
        return 'Cada golpe que le das puede devolverte daño con un breve retraso.';
      case EventoMonstruo.vampiro:
        return 'El daño que te hace se lo cura a sí mismo.';
      case EventoMonstruo.espinas:
        return 'Algunas de tus repeticiones te rebotan parte del daño.';
      case EventoMonstruo.corazaAlterna:
        return 'Alterna entre ser inmune a flexiones o a sentadillas; cambia de ejercicio en el momento justo.';
      case EventoMonstruo.fenix:
        return 'Al morir revive una vez con poca vida.';
      case EventoMonstruo.enjambre:
        return 'Al recibir un golpe muy fuerte se divide en una copia más débil.';
      case EventoMonstruo.lasDesgracias:
        return 'Cada repetición fallida cura un poco al enemigo.';
      case EventoMonstruo.tusFantasmas:
        return 'El enemigo es tan fuerte como tu mejor rendimiento pasado.';
      case EventoMonstruo.ataqueTelegrafiado:
        return 'Avisa un golpe con cuenta atrás; completa una repetición a tiempo para esquivarlo.';
      case EventoMonstruo.adaptacion:
        return 'Predice tu ritmo: si repites la misma cadencia te resiste; varía el tempo para seguir hiriéndolo.';
      case EventoMonstruo.refuerzos:
        return 'Cada cierto tiempo invoca un aliado más débil que se suma al combate.';
      case EventoMonstruo.economia:
        return 'Acumula energía con el tiempo y la gasta en mejoras (curarse, escudo o furia).';
    }
  }
}

/// Eventos que afectan al escenario de un nivel completo.
enum EventoNivel {
  oscuridad,
  tormenta,
  cronometro,
  poseEspejada,
  silencio,
  cambioEjercicio,
  ventisca,
  velocidadLuz,
  metronomo,
  crescendo,
  intervalos,
  sobrecarga,
  berserker,
  cargaExplosiva,
  calentamiento,
  nieblaToxica,
  apagon,
  terremoto,
  flaqueza,
  comboPerfecto,
  segundoAliento,
  pausaObligada,
  feedbackMentiroso;

  String toValue() => name;

  static EventoNivel? fromValue(dynamic value) {
    if (value == null) return null;
    final str = value.toString();
    for (final e in EventoNivel.values) {
      if (e.name == str) return e;
    }
    return null;
  }

  String get etiqueta {
    switch (this) {
      case EventoNivel.oscuridad:       return 'Oscuridad';
      case EventoNivel.tormenta:        return 'Tormenta';
      case EventoNivel.cronometro:      return 'Cronómetro';
      case EventoNivel.poseEspejada:    return 'Pose espejada';
      case EventoNivel.silencio:        return 'Silencio';
      case EventoNivel.cambioEjercicio: return 'Cambio de ejercicio';
      case EventoNivel.ventisca:        return 'Ventisca';
      case EventoNivel.velocidadLuz:    return 'A la velocidad de la luz';
      case EventoNivel.metronomo:       return 'Metrónomo';
      case EventoNivel.crescendo:       return 'Crescendo';
      case EventoNivel.intervalos:      return 'Intervalos';
      case EventoNivel.sobrecarga:      return 'Sobrecarga';
      case EventoNivel.berserker:       return 'Berserker';
      case EventoNivel.cargaExplosiva:  return 'Carga explosiva';
      case EventoNivel.calentamiento:   return 'Calentamiento';
      case EventoNivel.nieblaToxica:    return 'Niebla tóxica';
      case EventoNivel.apagon:          return 'Apagón';
      case EventoNivel.terremoto:       return 'Terremoto';
      case EventoNivel.flaqueza:        return 'Flaqueza';
      case EventoNivel.comboPerfecto:   return 'Combo perfecto';
      case EventoNivel.segundoAliento:  return 'Segundo aliento';
      case EventoNivel.pausaObligada:   return 'Pausa obligada';
      case EventoNivel.feedbackMentiroso: return 'Reflejo engañoso';
    }
  }

  String get descripcion {
    switch (this) {
      case EventoNivel.oscuridad:
        return 'La pantalla se oscurece y dificulta la visibilidad.';
      case EventoNivel.tormenta:
        return 'Efectos visuales que distraen al jugador.';
      case EventoNivel.cronometro:
        return 'Hay un tiempo límite para derrotar al monstruo.';
      case EventoNivel.poseEspejada:
        return 'Hay que usar el lado opuesto del cuerpo.';
      case EventoNivel.silencio:
        return 'No suena la música, modo concentración.';
      case EventoNivel.cambioEjercicio:
        return 'El ejercicio requerido cambia a mitad del nivel.';
      case EventoNivel.ventisca:
        return 'El frío te frena: si haces las repeticiones muy rápido, hacen menos daño.';
      case EventoNivel.velocidadLuz:
        return 'El ritmo lo es todo: si tardas demasiado entre repeticiones, hacen menos daño.';
      case EventoNivel.metronomo:
        return 'Mantén un ritmo exacto: dentro del compás haces más daño, fuera de él menos.';
      case EventoNivel.crescendo:
        return 'El ritmo exigido se acelera a medida que avanza el combate.';
      case EventoNivel.intervalos:
        return 'Alterna fases de esprint y descanso; las reps en descanso hacen menos daño.';
      case EventoNivel.sobrecarga:
        return 'Repeticiones seguidas acumulan un multiplicador de daño; detenerte lo reinicia.';
      case EventoNivel.berserker:
        return 'Cuanta menos vida tienes, más daño haces.';
      case EventoNivel.cargaExplosiva:
        return 'Tus repeticiones cargan un golpe; pausa para liberarlo todo de una vez.';
      case EventoNivel.calentamiento:
        return 'Tu daño empieza bajo y crece con cada repetición.';
      case EventoNivel.nieblaToxica:
        return 'Pierdes vida lentamente con el paso del tiempo.';
      case EventoNivel.apagon:
        return 'La pantalla se oscurece por ráfagas.';
      case EventoNivel.terremoto:
        return 'La pantalla tiembla y dificulta la lectura del movimiento.';
      case EventoNivel.flaqueza:
        return 'Aparece la tentación de rendirse; resistir todo el combate da recompensa extra.';
      case EventoNivel.comboPerfecto:
        return 'Encadena repeticiones perfectas para acumular daño extra; una imperfecta rompe la cadena.';
      case EventoNivel.segundoAliento:
        return 'Con poca vida, tus repeticiones perfectas también te curan.';
      case EventoNivel.pausaObligada:
        return 'Por ráfagas avisadas debes DETENERTE: moverte durante el aviso te hace daño.';
      case EventoNivel.feedbackMentiroso:
        return 'La barra de progreso miente a ratos; fíate de tu cuerpo, no de la pantalla.';
    }
  }
}
