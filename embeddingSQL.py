def getSQL_IVSM(modelName, sourceDataSQL):

    sqlPart_01 = f"""select
            id,
            txt,
            IDS as input_ids,
            attention_mask
        from ivsm.tokenizer_encode(
            on ({sourceDataSQL})
            on (select model as tokenizer from embeddings_tokenizers where model_id = '{modelName}') DIMENSION
            USING
                ColumnsToPreserve('doc_id','text_id','txt')
                OutputFields('IDS', 'ATTENTION_MASK')
                MaxLength(1024)
                PadToMaxLength('True')
                TokenDataType('INT64')
        ) a"""
    
    sqlPart_02 = f"""
        select 
                *
        from ivsm.IVSM_score(
                on ({sqlPart_01})  -- table with data to be scored
                on (select * from embeddings_models where model_id = '{modelName}') dimension
                using
                    ColumnsToPreserve('doc_id','text_id','txt') -- columns to be copied from input table
                    ModelType('ONNX') -- model format
                    BinaryInputFields('input_ids', 'attention_mask') -- enables binary input vectors
                    BinaryOutputFields('sentence_embedding')
                    Caching('inquery') -- tun on model caching within the query
            ) b """
    
    embeddingSQL = f"""
        select 
                *
        from ivsm.vector_to_columns(
                on ({sqlPart_02})
                using
                    ColumnsToPreserve('doc_id','text_id','txt')
                    VectorDataType('FLOAT32')
                    VectorLength(384)
                    OutputColumnPrefix('emb_')
                    InputColumnName('sentence_embedding')
            ) c """

    return embeddingSQL

def getSQL_BYOM(modelName, sourceDataSQL):

    embeddingSQL = f"""SELECT * FROM ONNXEmbeddings(
    	ON ({sourceDataSQL}) AS InputTable
    	on (select model_id, model from embeddings_models where model_id = '{modelName}') DIMENSION
        on (select tokenizer from embeddings_tokenizers where model_id = '{modelName}') DIMENSION 
    	
    	USING
    	Accumulate('doc_id','text_id','txt')
    	ModelOutputTensor('sentence_embedding')
        OutputFormat('FLOAT(384)')
    ) as sqlmr
    """
    return embeddingSQL
