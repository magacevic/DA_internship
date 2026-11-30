USE FoodMarket;
GO

create or alter procedure dbo.run_elt_pipeline
as
begin
	set nocount on;

	begin try
		print 'Starting pipeline';

		exec bronze.load_all
			@folder_path = 'C:\Users\masa.gacevic\Desktop\DA_intern';

		print 'Bronze layer added';

		exec silver.load_all;

		print 'Silver layer added';

		exec gold.load_all;

		print 'Gold layer added'; 
	end try
	begin catch
		
		print 'ELT pipeline failed';
		throw;
	end catch
end;
go

exec dbo.run_elt_pipeline;

select
    s.name as schema_name,
    t.name as table_name,
    sum(p.rows) as row_count
from sys.tables t
join sys.schemas s
    on t.schema_id = s.schema_id
join sys.partitions p
    on t.object_id = p.object_id
where p.index_id in (0, 1)
group by
    s.name,
    t.name
order by
    s.name,
    t.name;