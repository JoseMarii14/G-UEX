package es.unex.aos.msgateway.exception;

import graphql.GraphQLError;
import graphql.GraphqlErrorBuilder;
import graphql.schema.DataFetchingEnvironment;
import org.springframework.graphql.execution.DataFetcherExceptionResolverAdapter;
import org.springframework.graphql.execution.ErrorType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClientResponseException;

@Component
public class GraphQlExceptionHandler extends DataFetcherExceptionResolverAdapter {

    @Override
    protected GraphQLError resolveToSingleError(Throwable ex, DataFetchingEnvironment env) {
        if (ex instanceof RestClientResponseException restEx) {
            ErrorType type = restEx.getStatusCode().value() == 404
                    ? ErrorType.NOT_FOUND
                    : ErrorType.BAD_REQUEST;

            String detalle = restEx.getResponseBodyAsString();
            String mensaje = detalle.isBlank()
                    ? "Error en el microservicio destino (HTTP " + restEx.getStatusCode().value() + ")"
                    : detalle;

            return GraphqlErrorBuilder.newError(env)
                    .errorType(type)
                    .message(mensaje)
                    .build();
        }
        return null;
    }
}