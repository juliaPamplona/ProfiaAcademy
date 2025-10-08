package com.example.model;

import org.springframework.stereotype.Repository;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;

@Repository
public class TarefaRepository {

    // Um Map thread-safe para simular nosso banco de dados
    private final Map<Long, Tarefa> tarefas = new ConcurrentHashMap<>();
    
    // Um contador thread-safe para gerar IDs únicos
    private final AtomicLong contador = new AtomicLong();

    public List<Tarefa> findAll() {
        return new ArrayList<>(tarefas.values());
    }

    public Optional<Tarefa> findById(Long id) {
        return Optional.ofNullable(tarefas.get(id));
    }

    public Tarefa save(Tarefa tarefa) {
        if (tarefa.getId() == null) {
            // Se é uma nova tarefa, gera um novo ID
            long novoId = contador.incrementAndGet();
            tarefa.setId(novoId);
        }
        // Adiciona ou atualiza a tarefa no Map
        tarefas.put(tarefa.getId(), tarefa);
        return tarefa;
    }

    public void deleteById(Long id) {
        tarefas.remove(id);
    }
}