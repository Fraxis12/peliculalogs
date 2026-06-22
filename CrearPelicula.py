import boto3
import json
import uuid
import os

def lambda_handler(event, context):
    try:
        body = event.get('body', event)

        if isinstance(body, str):
            body = json.loads(body)

        if not isinstance(body, dict):
            raise ValueError('El body debe ser un objeto JSON')

        if 'tenant_id' not in body:
            raise ValueError('El body debe incluir tenant_id')

        if 'pelicula_datos' not in body:
            raise ValueError('El body debe incluir pelicula_datos')

        tenant_id = body['tenant_id']
        pelicula_datos = body['pelicula_datos']

        if not tenant_id:
            raise ValueError('tenant_id no puede estar vacío')

        if not isinstance(pelicula_datos, dict):
            raise ValueError('pelicula_datos debe ser un objeto JSON')

        nombre_tabla = os.environ["TABLE_NAME"]
        pelicula_uuid = str(uuid.uuid1())
        pelicula = {
            'tenant_id': tenant_id,
            'uuid': pelicula_uuid,
            'pelicula_datos': pelicula_datos
        }

        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(nombre_tabla)
        table.put_item(Item=pelicula)

        print(json.dumps({
            'tipo': 'INFO',
            'log_datos': {
                'mensaje': 'Película registrada correctamente',
                'tenant_id': tenant_id,
                'uuid': pelicula_uuid,
                'pelicula_datos': pelicula_datos
            }
        }, ensure_ascii=False))

        return {
            'statusCode': 200,
            'body': json.dumps({
                'mensaje': 'Película registrada correctamente',
                'pelicula': pelicula
            }, ensure_ascii=False)
        }

    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
        entrada = event.get('body', event) if isinstance(event, dict) else event

        print(json.dumps({
            'tipo': 'ERROR',
            'log_datos': {
                'mensaje': 'Error al registrar película',
                'error': str(error),
                'entrada': entrada
            }
        }, ensure_ascii=False))

        return {
            'statusCode': 400,
            'body': json.dumps({
                'mensaje': 'Error al registrar película',
                'error': str(error)
            }, ensure_ascii=False)
        }

    except Exception as error:
        entrada = event.get('body', event) if isinstance(event, dict) else event

        print(json.dumps({
            'tipo': 'ERROR',
            'log_datos': {
                'mensaje': 'Error al registrar película',
                'error': str(error),
                'entrada': entrada
            }
        }, ensure_ascii=False))

        return {
            'statusCode': 500,
            'body': json.dumps({
                'mensaje': 'Error interno al registrar película',
                'error': str(error)
            }, ensure_ascii=False)
        }
