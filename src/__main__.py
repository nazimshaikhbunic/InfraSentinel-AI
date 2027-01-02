if __name__ == "__main__":
    try:
        from multiprocessing import freeze_support

        freeze_support()
        from infrasentinel.launcher import main
    except KeyboardInterrupt:
        # Ctrl+C can arrive before the launcher's signal handling is ready.
        raise SystemExit(0) from None

    raise SystemExit(main())
