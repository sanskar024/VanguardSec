CREATE OR REPLACE FUNCTION immutable_event() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable'; END; $$;
CREATE OR REPLACE TRIGGER no_edit BEFORE UPDATE OR DELETE ON events FOR EACH ROW EXECUTE FUNCTION immutable_event();
DO $$ DECLARE t text; BEGIN FOREACH t IN ARRAY ARRAY['events','edges','plans','budget','resources'] LOOP
EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY',t);
EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY',t);
IF NOT EXISTS(SELECT FROM pg_policies WHERE tablename=t AND policyname='scope') THEN
EXECUTE format('CREATE POLICY scope ON %I USING (tenant=current_setting(''lab.tenant''))',t);
END IF; END LOOP; END $$;
