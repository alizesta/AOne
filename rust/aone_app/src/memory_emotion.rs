        recovered.shutdown();
        let _ = fs::remove_dir_all(root);
    }

    #[test]
    fn memory_embedding_provider_indexes_and_query_failure_falls_back_to_lexical() {
        let root = test_root("memory-embedding");
        let monotonic = Arc::new(ManualClock::new(1_800_000_000));
        let binding = MemoryEmbeddingBinding::new(
            MemoryEmbeddingContract::new("test/fixed-embedding", 1, 16, 1024).unwrap(),
            Arc::new(ConstantEmbedding),
            monotonic.clone(),
        );
        let wall = Arc::new(ManualClock::new(1_800_000_000));
        let domains = MemoryEmotionServices::new_with_legacy_files_and_embedding(
            test_checkpoint_store(),
            root.join("emotion"),
            root.join("memory"),
            profiles(),
            HashMap::new(),
            Some(binding),
            wall,
        )
        .unwrap();
        let (builder, _, memory) = domains.register_into(RuntimeBuilder::new());
        let mut runtime = builder.build().unwrap();
        runtime.start().unwrap();

        let kira = CharacterId::new("kira").unwrap();
        memory
            .add_note(&kira, "My preferred instrument is a classical guitar", None)
            .unwrap();
        let deadline = Deadline::after(monotonic.as_ref(), std::time::Duration::from_secs(2));
        let index_deadline = std::time::Instant::now() + std::time::Duration::from_secs(2);
        while memory.vector_count(&kira).unwrap() == 0 {
            assert!(
                std::time::Instant::now() < index_deadline,
                "MemoryService vector worker did not persist the pending embedding"
            );
            std::thread::sleep(std::time::Duration::from_millis(5));
        }
        let hybrid = memory
            .retrieve_with_embedding(&kira, "preferred instrument guitar", 8, &deadline)
            .unwrap();
        assert!(!hybrid.is_empty());
        assert_eq!(memory.vector_count(&kira).unwrap(), 1);

        // The production prompt builder must use the same configured embedding binding
        // and preserve the fact's full stored fields when resolving retrieval candidates.
        let context = memory
            .build_context(
                &kira,
                &[],
                false,
                Some("preferred instrument guitar"),
                2_000,
            )
            .unwrap();
        assert!(context.contains("classical guitar"), "{context}");

        monotonic.advance(std::time::Duration::from_secs(3));
        let expired = Deadline::after(monotonic.as_ref(), std::time::Duration::ZERO);
        let lexical = memory
            .retrieve_with_embedding(&kira, "preferred instrument guitar", 8, &expired)
            .unwrap();
        assert!(!lexical.is_empty());
        let fallback_context = memory
            .build_context(
                &kira,
                &[],
                false,
                Some("preferred instrument guitar"),
                2_000,
            )
            .unwrap();
        assert!(fallback_context.contains("classical guitar"), "{fallback_context}");

        runtime.shutdown();
        assert!(memory.last_error().unwrap().is_none());